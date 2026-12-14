// RotEv2 - Science Olympiad EV firmware (single-file Arduino sketch)
// Hardware baseline follows pid.ino conventions:
// - motorWrite1(-duty) = RIGHT wheel forward
// - motorWrite2(+duty) = LEFT  wheel forward
// - enc1Angle() normal, enc2Angle() inverted


#include <TektiteRotEv.h>


RotEv rotev;


// ---------------- Defaults ----------------
#define DEF_WHEEL_DIAM_MM      53.0f
#define DEF_TARGET_DIST_CM     744.0f
#define DEF_TARGET_TIME_S       16.0f
#define DEF_BONUS_MODE         true
#define DEF_CAN_GAP_CM          6.7f
#define DEF_CAN_OUTER_EDGE_CM  90.5f
#define DEF_BONUS_TARGET_CM   (DEF_CAN_OUTER_EDGE_CM - 0.5f * DEF_CAN_GAP_CM)
#define DEF_DIST_SCALE          0.9820f
#define DEF_STOP_LEAD_CM        13.0f
#define DEF_POST_TRIM_CM         0.0f


#define DEF_RAMP_TIME_S         1.0f
#define DEF_DECEL_DIST_CM      40.0f
#define DEF_MAX_DUTY            0.65f


#define DEF_VEL_FF              0.0060f
#define DEF_VEL_KP              0.0035f
#define DEF_VEL_KI              0.0010f
#define VEL_I_LIMIT            60.0f


#define DEF_HDG_KP              1.20f
#define DEF_HDG_KI              0.04f
#define DEF_HDG_KD              0.10f
#define HDG_I_LIMIT             2.0f


#define DEF_CURVE_FRAC          0.40f
#define DEF_CURVE_GAIN          1.00f
#define DEF_LOOKAHEAD_CM      140.0f
#define DEF_MAX_CORR_DEG       12.0f
#define DEF_HEADING_TRIM_DEG   -0.51f
#define DEF_TURN_BIAS_DUTY      0.0f


#define CONTROL_INTERVAL_US    5000u
#define TELEMETRY_MS             50u
#define BRAKE_HOLD_MS           400u
#define GYRO_CAL_SAMPLES        600
#define GYRO_CAL_DELAY_US      1500


struct Config {
  float wheelDiamMm = DEF_WHEEL_DIAM_MM;
  float targetDist = DEF_TARGET_DIST_CM;
  float targetTime = DEF_TARGET_TIME_S;
  bool bonusMode = DEF_BONUS_MODE;
  float canGapCm = DEF_CAN_GAP_CM;
  float canOuterEdgeCm = DEF_CAN_OUTER_EDGE_CM;  // Reference measurement only.
  float bonusTargetCm = DEF_BONUS_TARGET_CM;     // Actual peak lateral target at the bonus line.
  float distScale = DEF_DIST_SCALE;
  float stopLeadCm = DEF_STOP_LEAD_CM;
  float postTrimCm = DEF_POST_TRIM_CM;


  float rampTime = DEF_RAMP_TIME_S;
  float decelDist = DEF_DECEL_DIST_CM;
  float maxDuty = DEF_MAX_DUTY;


  float velFf = DEF_VEL_FF;
  float velKp = DEF_VEL_KP;
  float velKi = DEF_VEL_KI;


  float hdgKp = DEF_HDG_KP;
  float hdgKi = DEF_HDG_KI;
  float hdgKd = DEF_HDG_KD;


  float curveFrac = DEF_CURVE_FRAC;
  float curveGain = DEF_CURVE_GAIN;
  float lookaheadCm = DEF_LOOKAHEAD_CM;
  float maxCorrDeg = DEF_MAX_CORR_DEG;
  float headingTrimDeg = DEF_HEADING_TRIM_DEG;
  float turnBiasDuty = DEF_TURN_BIAS_DUTY;


  float wheelRadiusCm() const { return wheelDiamMm * 0.05f * distScale; }
  float autoBonusTargetCm() const { return bonusMode ? fmaxf(canOuterEdgeCm - canGapCm * 0.5f, 0.0f) : 0.0f; }
  float lateralCm() const { return bonusMode ? fmaxf(bonusTargetCm, 0.0f) : 0.0f; }
} cfg;


enum RunState { UNCALIBRATED, READY, RUNNING, BRAKING, STOPPED };
RunState state = UNCALIBRATED;


class EncoderTracker {
public:
  void begin(bool invert, float wheelRadiusCmIn) {
    inv = invert;
    wheelRadiusCm = wheelRadiusCmIn;
    cumRad = 0.0f;
    hasPrev = false;
  }


  void update(float angleRad) {
    if (!hasPrev) {
      prev = angleRad;
      hasPrev = true;
      return;
    }
    float d = angleRad - prev;
    if (d > PI) d -= TWO_PI;
    if (d < -PI) d += TWO_PI;
    if (inv) d = -d;
    cumRad += d;
    prev = angleRad;
  }


  float cm() const { return cumRad * wheelRadiusCm; }


  void reset() {
    cumRad = 0.0f;
    hasPrev = false;
  }


private:
  bool inv = false;
  bool hasPrev = false;
  float prev = 0.0f;
  float cumRad = 0.0f;
  float wheelRadiusCm = 2.65f;
};


EncoderTracker encRight;
EncoderTracker encLeft;


float gyroBias = 0.0f;
float distCm = 0.0f;      // Wheel-path distance.
float xCm = 0.0f;         // Odometry forward distance.
float yCm = 0.0f;         // Odometry left/right offset from centerline. +left, -right.
float speedCmS = 0.0f;
float headingRad = 0.0f;
float yawRateRadS = 0.0f;
float velIntegral = 0.0f;
float hdgIntegral = 0.0f;
float lastRightCm = 0.0f;
float lastLeftCm = 0.0f;


uint32_t runStartMs = 0;
uint32_t brakeStartMs = 0;
uint32_t lastControlUs = 0;
uint32_t lastTelemetryMs = 0;
uint32_t lastSenseUs = 0;
float lastDistForSpeed = 0.0f;


char cmdBuf[128];
uint8_t cmdLen = 0;


// Bonus path-length compensation:
// targetDist is centerline distance; effectiveTargetDistCm is wheel-path distance.
const int BONUS_LUT_POINTS = 240;
float bonusX[BONUS_LUT_POINTS + 1];
float bonusY[BONUS_LUT_POINTS + 1];
float bonusS[BONUS_LUT_POINTS + 1];
float effectiveTargetDistCm = DEF_TARGET_DIST_CM;


float wrapAngleRad(float angleRad) {
 while (angleRad > PI) angleRad -= TWO_PI;
 while (angleRad < -PI) angleRad += TWO_PI;
 return angleRad;
}


float headingFromCenterlineX(float xCmIn) {
  if (!cfg.bonusMode) return 0.0f;


  float half = cfg.targetDist * 0.5f;
  float curveLen = fmaxf(cfg.targetDist * cfg.curveFrac, 1.0f);
  float start = half - curveLen;
  float end = half + curveLen;


  if (xCmIn >= start && xCmIn <= end) {
    float lambda = 2.0f * curveLen;
    float A = PI * cfg.lateralCm() / lambda * cfg.curveGain;
    float phase = TWO_PI * (xCmIn - start) / lambda;
    return A * sinf(phase);
  }


  if (xCmIn > end && xCmIn < cfg.targetDist && fabsf(cfg.postTrimCm) > 0.01f) {
    float postLen = cfg.targetDist - end;
    if (postLen > 1.0f) {
      float u = (xCmIn - end) / postLen;
      float B = (cfg.postTrimCm * PI) / (2.0f * postLen);
      return B * sinf(PI * u);
    }
  }


  return 0.0f;
}


float interpTable(const float *xs, const float *ys, int n, float xQuery) {
  if (xQuery <= xs[0]) return ys[0];
  if (xQuery >= xs[n]) return ys[n];


  int lo = 0;
  int hi = n;
  while (hi - lo > 1) {
    int mid = (lo + hi) / 2;
    if (xs[mid] < xQuery) lo = mid;
    else hi = mid;
  }


  float x0 = xs[lo];
  float x1 = xs[hi];
  float y0 = ys[lo];
  float y1 = ys[hi];
  float t = (xQuery - x0) / fmaxf(x1 - x0, 1.0e-6f);
  return y0 + t * (y1 - y0);
}


void rebuildBonusPathModel() {
  bonusX[0] = 0.0f;
  bonusY[0] = 0.0f;
  bonusS[0] = 0.0f;


  if (!cfg.bonusMode) {
    effectiveTargetDistCm = cfg.targetDist + cfg.stopLeadCm;
    for (int i = 1; i <= BONUS_LUT_POINTS; i++) {
      float x = cfg.targetDist * i / BONUS_LUT_POINTS;
      bonusX[i] = x;
      bonusY[i] = 0.0f;
      bonusS[i] = x;
    }
    return;
  }


  float dx = cfg.targetDist / BONUS_LUT_POINTS;
  for (int i = 1; i <= BONUS_LUT_POINTS; i++) {
    float x1 = i * dx;
    float x0 = (i - 1) * dx;
    float xm = 0.5f * (x0 + x1);
    float th = headingFromCenterlineX(xm);
    float c = cosf(th);
    if (c < 0.25f) c = 0.25f;


    bonusX[i] = x1;
    bonusY[i] = bonusY[i - 1] + tanf(th) * dx;
    bonusS[i] = bonusS[i - 1] + (dx / c);
  }


  effectiveTargetDistCm = bonusS[BONUS_LUT_POINTS] + cfg.stopLeadCm;
}


float centerlineFromPathDist(float pathCm) {
  if (!cfg.bonusMode) return pathCm;
  if (pathCm <= 0.0f) return 0.0f;
  if (pathCm >= effectiveTargetDistCm) return cfg.targetDist;


  return interpTable(bonusS, bonusX, BONUS_LUT_POINTS, pathCm);
}


float lateralFromCenterlineX(float xCmIn) {
  if (!cfg.bonusMode) return 0.0f;
  return interpTable(bonusX, bonusY, BONUS_LUT_POINTS, xCmIn);
}


void hardStopAndDisable() {
  rotev.motorWrite1(0.0f);
  rotev.motorWrite2(0.0f);
  delay(BRAKE_HOLD_MS);
  rotev.motorEnable(false);
}


void resetRunState() {
  encRight.reset();
  encLeft.reset();


  distCm = 0.0f;
  xCm = 0.0f;
  yCm = 0.0f;
  speedCmS = 0.0f;
  headingRad = 0.0f;
  yawRateRadS = 0.0f;
  velIntegral = 0.0f;
  hdgIntegral = 0.0f;
  lastRightCm = 0.0f;
  lastLeftCm = 0.0f;


  lastSenseUs = micros();
  lastDistForSpeed = 0.0f;
  lastControlUs = lastSenseUs;


  // Prime the trackers with the current absolute angles.
  encRight.update(rotev.enc1Angle());
  encLeft.update(rotev.enc2Angle());
}


void calibrateGyro() {
  rotev.ledWrite(0.0f, 0.0f, 0.2f);
  Serial.print("Calibrating gyro");
  double sum = 0.0;
  for (int i = 0; i < GYRO_CAL_SAMPLES; i++) {
    sum += rotev.readYawRate();
    if (i % 120 == 0) Serial.print('.');
    delayMicroseconds(GYRO_CAL_DELAY_US);
  }
  gyroBias = (float)(sum / GYRO_CAL_SAMPLES);
  Serial.println(" bias=" + String(gyroBias, 6) + " rad/s");
}


void updateSensors() {
  uint32_t nowUs = micros();
  float dt = (nowUs - lastSenseUs) * 1e-6f;
  if (dt <= 0.0f) return;
  if (dt > 0.05f) {
    lastSenseUs = nowUs;
    return;
  }
  lastSenseUs = nowUs;


  float prevHeading = headingRad;
  float yaw = rotev.readYawRate() - gyroBias;
  yawRateRadS = yaw;
  headingRad = wrapAngleRad(headingRad + yaw * dt);


  encRight.update(rotev.enc1Angle());
  encLeft.update(rotev.enc2Angle());


  float rightCm = encRight.cm();
  float leftCm = encLeft.cm();
  float dRight = rightCm - lastRightCm;
  float dLeft = leftCm - lastLeftCm;
  lastRightCm = rightCm;
  lastLeftCm = leftCm;


  float dCenter = 0.5f * (dRight + dLeft);
  float headingMid = wrapAngleRad(0.5f * (prevHeading + headingRad));


  distCm += dCenter;
  xCm += dCenter * cosf(headingMid);
  yCm += dCenter * sinf(headingMid);


  float rawSpeed = (distCm - lastDistForSpeed) / dt;
  rawSpeed = constrain(rawSpeed, -350.0f, 350.0f);
  speedCmS = 0.90f * speedCmS + 0.10f * rawSpeed;
  lastDistForSpeed = distCm;
}


float computeTargetSpeed(float elapsedS, float distNowCm) {
  float remaining = effectiveTargetDistCm - distNowCm;
  float timeLeft = cfg.targetTime - elapsedS;
  if (remaining <= 0.0f) return 0.0f;


  float nominal = effectiveTargetDistCm / fmaxf(cfg.targetTime, 0.1f);
  float decelRate = (nominal * nominal) / fmaxf(2.0f * cfg.decelDist, 1.0f);
  float decelLimit = sqrtf(fmaxf(0.0f, 2.0f * decelRate * remaining));


  float cruise;
  if (elapsedS < cfg.rampTime) {
    cruise = nominal * (elapsedS / fmaxf(cfg.rampTime, 0.05f));
  } else if (timeLeft > 0.3f) {
    cruise = remaining / timeLeft;
  } else {
    cruise = 0.0f;
  }


  cruise = constrain(cruise, 1.5f, 140.0f);
  return fminf(cruise, decelLimit);
}


float computeTargetHeading(float forwardXcm) {
  float refHeading = headingFromCenterlineX(forwardXcm);
  float refY = lateralFromCenterlineX(forwardXcm);
  float crossTrackHeading = atan2f(refY - yCm, fmaxf(cfg.lookaheadCm, 10.0f));
  float maxCorrRad = cfg.maxCorrDeg * DEG_TO_RAD;
  crossTrackHeading = constrain(crossTrackHeading, -maxCorrRad, maxCorrRad);
  return wrapAngleRad(refHeading + crossTrackHeading + cfg.headingTrimDeg * DEG_TO_RAD);
}


void writeMotorFromDuty(float rightDuty, float leftDuty) {
  rightDuty = constrain(rightDuty, 0.0f, 0.92f);
  leftDuty = constrain(leftDuty, 0.0f, 0.92f);
  rotev.motorWrite1(-rightDuty);
  rotev.motorWrite2(leftDuty);
}


void printConfig() {
  Serial.println(F("\n=== RotEv2 Config ==="));
 Serial.println("wd wheel(mm): " + String(cfg.wheelDiamMm, 2));
 Serial.println("ds scale    : " + String(cfg.distScale, 4));
 Serial.println("sl lead(cm) : " + String(cfg.stopLeadCm, 2));
 Serial.println("pt trim(cm) : " + String(cfg.postTrimCm, 2));
 Serial.println("d  dist(cm): " + String(cfg.targetDist, 1));
  Serial.println("t  time(s) : " + String(cfg.targetTime, 2));
  Serial.println("b  bonus   : " + String(cfg.bonusMode ? "1" : "0"));
  Serial.println("g  can gap : " + String(cfg.canGapCm, 2));
  Serial.println("co edgeRef : " + String(cfg.canOuterEdgeCm, 2) + " (cm from center)");
  Serial.println("ba auto tgt: " + String(cfg.autoBonusTargetCm(), 2));
  Serial.println("bt path tgt: " + String(cfg.bonusTargetCm, 2));
  Serial.println("rt ramp(s) : " + String(cfg.rampTime, 2));
  Serial.println("dd decelcm : " + String(cfg.decelDist, 2));
  Serial.println("md maxDuty : " + String(cfg.maxDuty, 3));
  Serial.println("vf/vp/vi   : " + String(cfg.velFf, 4) + " / " + String(cfg.velKp, 4) + " / " + String(cfg.velKi, 4));
  Serial.println("hp gains   : " + String(cfg.hdgKp, 3) + " " + String(cfg.hdgKi, 3) + " " + String(cfg.hdgKd, 3));
  Serial.println("cf/cg      : " + String(cfg.curveFrac, 3) + " / " + String(cfg.curveGain, 3));
  Serial.println("la/mh      : " + String(cfg.lookaheadCm, 1) + " / " + String(cfg.maxCorrDeg, 2));
  Serial.println("gh/tb      : " + String(cfg.headingTrimDeg, 2) + " / " + String(cfg.turnBiasDuty, 3));
  Serial.println("eff dist   : " + String(effectiveTargetDistCm, 2) + " cm (path)");
  Serial.println(F("=====================\n"));
}


void processCommand(const char *ln) {
  float a, b, c;
  bool rebuildPath = false;


  if      (strncmp(ln, "hp ", 3) == 0 && sscanf(ln + 3, "%f %f %f", &a, &b, &c) == 3) { cfg.hdgKp = a; cfg.hdgKi = b; cfg.hdgKd = c; }
  else if (strncmp(ln, "rt ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.rampTime = a;
  else if (strncmp(ln, "dd ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.decelDist = a;
  else if (strncmp(ln, "md ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.maxDuty = a;
  else if (strncmp(ln, "cf ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.curveFrac = a; rebuildPath = true; }
  else if (strncmp(ln, "cg ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.curveGain = a; rebuildPath = true; }
  else if (strncmp(ln, "wd ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.wheelDiamMm = a; encRight.begin(false, cfg.wheelRadiusCm()); encLeft.begin(true, cfg.wheelRadiusCm()); resetRunState(); }
  else if (strncmp(ln, "ds ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.distScale = a; encRight.begin(false, cfg.wheelRadiusCm()); encLeft.begin(true, cfg.wheelRadiusCm()); resetRunState(); }
  else if (strncmp(ln, "sl ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.stopLeadCm = a; rebuildPath = true; }
  else if (strncmp(ln, "pt ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.postTrimCm = a; rebuildPath = true; }
  else if (strncmp(ln, "bt ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) { cfg.bonusTargetCm = a; rebuildPath = true; }
  else if (strncmp(ln, "vf ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.velFf = a;
  else if (strncmp(ln, "vp ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.velKp = a;
  else if (strncmp(ln, "vi ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.velKi = a;
  else if (strncmp(ln, "la ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.lookaheadCm = a;
  else if (strncmp(ln, "mh ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.maxCorrDeg = a;
  else if (strncmp(ln, "gh ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.headingTrimDeg = a;
  else if (strncmp(ln, "tb ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.turnBiasDuty = a;
  else if (ln[0] == 'd' && ln[1] == ' ' && sscanf(ln + 2, "%f", &a) == 1) { cfg.targetDist = a; rebuildPath = true; }
  else if (ln[0] == 't' && ln[1] == ' ' && sscanf(ln + 2, "%f", &a) == 1) cfg.targetTime = a;
  else if (ln[0] == 'b' && ln[1] == ' ' && sscanf(ln + 2, "%f", &a) == 1) { cfg.bonusMode = (a != 0.0f); rebuildPath = true; }
  else if (strncmp(ln, "co ", 3) == 0 && sscanf(ln + 3, "%f", &a) == 1) cfg.canOuterEdgeCm = a;
  else if (ln[0] == 'g' && ln[1] == ' ' && sscanf(ln + 2, "%f", &a) == 1) cfg.canGapCm = a;
  else if (ln[0] == 'p') { printConfig(); return; }
  else if (strncmp(ln, "cal", 3) == 0) { calibrateGyro(); return; }
  else { Serial.println("Unknown: " + String(ln)); return; }


  if (rebuildPath) rebuildBonusPathModel();
  Serial.println("OK");
}


void handleSerial() {
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') {
      if (cmdLen > 0) {
        cmdBuf[cmdLen] = '\0';
        processCommand(cmdBuf);
        cmdLen = 0;
      }
    } else if (cmdLen < sizeof(cmdBuf) - 1) {
      cmdBuf[cmdLen++] = c;
    }
  }
}


void setup() {
  Serial.begin(115200);
  rotev.begin();
  encRight.begin(false, cfg.wheelRadiusCm());
  encLeft.begin(true, cfg.wheelRadiusCm());
  rebuildBonusPathModel();
  resetRunState();


  Serial.println("\nRotEv2 cleaned base ready.");
  printConfig();
  Serial.println("GO #1 = calibrate gyro, GO #2 = start run, STOP = reset.");
  rotev.ledWrite(0.15f, 0.10f, 0.0f);
}


void loop() {
  static bool goWasPressed = false;
  updateSensors();


  if (state == UNCALIBRATED || state == READY) handleSerial();


  if (rotev.stopButtonPressed() && state != UNCALIBRATED) {
    hardStopAndDisable();
    gyroBias = 0.0f;
    headingRad = 0.0f;
    state = UNCALIBRATED;
    goWasPressed = false;
    Serial.println("Reset complete. Press GO to calibrate.");
    rotev.ledWrite(0.15f, 0.10f, 0.0f);
    delay(300);
    return;
  }


  switch (state) {
    case UNCALIBRATED:
      if (rotev.goButtonPressed() && !goWasPressed) goWasPressed = true;
      if (!rotev.goButtonPressed() && goWasPressed) {
        goWasPressed = false;
        calibrateGyro();
        resetRunState();
        state = READY;
        rotev.ledWrite(0.0f, 0.10f, 0.0f);
        Serial.println("Calibrated. Press GO to start.");
      }
      break;


    case READY:
      if (rotev.goButtonPressed() && !goWasPressed) goWasPressed = true;
      if (!rotev.goButtonPressed() && goWasPressed) {
        goWasPressed = false;
        rebuildBonusPathModel();
        resetRunState();
        runStartMs = millis();
        lastTelemetryMs = runStartMs;
        lastControlUs = micros();
        rotev.motorEnable(true);
        state = RUNNING;
        rotev.ledWrite(0.0f, 0.0f, 0.15f);
        Serial.println("=== RUN START ===");
        Serial.println("t\tpath\tx\ty\tspd\ttgt\thdg\ttgtH\trOut\tlOut");
      }
      break;


    case RUNNING: {
      uint32_t nowUs = micros();
      if (nowUs - lastControlUs < CONTROL_INTERVAL_US) break;
      float dt = (nowUs - lastControlUs) * 1e-6f;
      lastControlUs = nowUs;


      float elapsed = (millis() - runStartMs) / 1000.0f;
      float remaining = effectiveTargetDistCm - distCm;
      float xRemaining = (cfg.targetDist + cfg.stopLeadCm) - xCm;
      bool nearTarget = (xRemaining <= 1.0f) && (fabsf(speedCmS) < 1.8f);
      bool pastTarget = (xRemaining < -5.0f);
      bool overtime = (elapsed > cfg.targetTime + 3.0f);


      if (nearTarget || pastTarget || overtime) {
        rotev.motorWrite1(0.0f);
        rotev.motorWrite2(0.0f);
        brakeStartMs = millis();
        state = BRAKING;
        rotev.ledWrite(0.08f, 0.0f, 0.08f);
        Serial.println("--- RUN COMPLETE ---");
        Serial.println("path=" + String(distCm, 1) + "cm  target(path)=" + String(effectiveTargetDistCm, 1) + "cm");
        Serial.println("x/y=" + String(xCm, 1) + " / " + String(yCm, 1) + " cm");
        Serial.println("time=" + String(elapsed, 2) + "s  target=" + String(cfg.targetTime, 2) + "s");
        break;
      }


      float tgtSpeed = computeTargetSpeed(elapsed, distCm);
      float tgtHeading = computeTargetHeading(xCm);


      float velErr = tgtSpeed - speedCmS;
      velIntegral += velErr * dt;
      velIntegral = constrain(velIntegral, -VEL_I_LIMIT, VEL_I_LIMIT);
      float baseDuty = cfg.velFf * tgtSpeed + cfg.velKp * velErr + cfg.velKi * velIntegral;
      baseDuty = constrain(baseDuty, 0.0f, cfg.maxDuty);


      float hdgErr = wrapAngleRad(tgtHeading - headingRad);
      hdgIntegral += hdgErr * dt;
      hdgIntegral = constrain(hdgIntegral, -HDG_I_LIMIT, HDG_I_LIMIT);
      float correction = cfg.hdgKp * hdgErr + cfg.hdgKi * hdgIntegral - cfg.hdgKd * yawRateRadS + cfg.turnBiasDuty;


      if (baseDuty < 0.02f) {
        correction = 0.0f;
      } else {
        correction = constrain(correction, -baseDuty, baseDuty);
      }


      float rightDuty = baseDuty + correction;
      float leftDuty = baseDuty - correction;
      writeMotorFromDuty(rightDuty, leftDuty);


      uint32_t nowMs = millis();
      if (nowMs - lastTelemetryMs >= TELEMETRY_MS) {
        lastTelemetryMs = nowMs;
        Serial.print(String(elapsed, 2) + "\t");
        Serial.print(String(distCm, 1) + "\t");
        Serial.print(String(xCm, 1) + "\t");
        Serial.print(String(yCm, 1) + "\t");
        Serial.print(String(speedCmS, 1) + "\t");
        Serial.print(String(tgtSpeed, 1) + "\t");
        Serial.print(String(headingRad * RAD_TO_DEG, 1) + "\t");
        Serial.print(String(tgtHeading * RAD_TO_DEG, 1) + "\t");
        Serial.print(String(-rightDuty, 3) + "\t");
        Serial.println(String(leftDuty, 3));
      }
      break;
    }


    case BRAKING:
      rotev.motorWrite1(0.0f);
      rotev.motorWrite2(0.0f);
      if (millis() - brakeStartMs >= BRAKE_HOLD_MS) {
        rotev.motorEnable(false);
        state = STOPPED;
        rotev.ledWrite(0.12f, 0.0f, 0.0f);
      }
      break;


    case STOPPED:
      if (rotev.goButtonPressed() && !goWasPressed) goWasPressed = true;
      if (!rotev.goButtonPressed() && goWasPressed) {
        goWasPressed = false;
        state = READY;
        rotev.ledWrite(0.0f, 0.10f, 0.0f);
        Serial.println("Ready for next run.");
      }
      break;
  }
}



