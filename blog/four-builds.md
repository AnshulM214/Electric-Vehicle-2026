# Electric Vehicle 2026

*Draft*

I spent most of our Science Olympiad Electric Vehicle season working on what the car would do after we pressed start. One of the hardest problems turned out to be what we did in the few seconds before that.

My partner and I split up the work. I took the lead on code, and my partner took the lead on the mechanical side. By the time we figured out how to line up the car with the target, we were on our fourth build.

## 1. Our own take on the Tektite

The actual Tektite kit didn’t arrive until late February. While we waited, we tried building our own version.

I wrote Python for a Raspberry Pi Pico 2. The idea was to use wheel encoders to track how far the car had traveled and a motion sensor to catch it drifting off course. Looking back at [my code](../custom/), you can see how much I was trying to get working at once. I even had a path planner for the bonus challenge.

The custom build failed. We still needed a car we could run, so we switched platforms.

## 2. The Pololu Zumo

<a href="https://drive.google.com/file/d/1fztp1DSARFalh5VUCrDENkyPcymvr3c4/view"><img src="media/zumo.jpg" width="360" alt="Pololu Zumo reference image showing the rubber tracks and front blade"></a>

[Watch the only video I have of our Zumo](https://drive.google.com/file/d/1fztp1DSARFalh5VUCrDENkyPcymvr3c4/view) · Private Google Drive link

*The photo above is a reference image of the Pololu Zumo 2040.*

The Zumo gave us a simple reason to move on. It was too slow to cover the distance in the time we had. Even if I could get it to stop exactly on target, we’d still be late.

## 3. LEGO EV3 and Pybricks

Flip our EV3 over and you can see how we fit the two motors side by side under the gray LEGO frame. On top, a short cable loops from each motor to the EV3 brick.

| Under the frame | Track assembly | EV3 from above |
| :---: | :---: | :---: |
| [![Underside of the LEGO chassis with both motors exposed](media/ev3-frame.jpg)](media/ev3-frame.jpg) | [![Detached LEGO track with its gears and axles](media/ev3-track.jpg)](media/ev3-track.jpg) | [![EV3 brick between the motors with both cables connected](media/ev3-brick.jpg)](media/ev3-brick.jpg) |

I used Pybricks to write my own software for the EV3. We got it running, but now we had a different problem. With the Zumo, we were worried about when we’d get there. With the EV3, it was where we’d stop. We still couldn’t get close enough to the target.

## 4. The Tektite kit

When the kit finally arrived, we upgraded the encoders so we could measure wheel movement more precisely. You can find my final code for States in [RotEv2.ino](../RotEv2/RotEv2.ino). My favorite part of [the earlier sketch](../rotev.ino) is how little math it takes to turn those measurements into an estimate of distance.

For each wheel, I multiply the change in angle in radians by the wheel radius. Then I average the two distances and add that to the running total.

```cpp
float avgDist = (distRight + distLeft) / 2.0;
distanceTraveled += avgDist;
```

That still leaves a pretty big question. Which way is the car pointing when that total is zero?

Imagine aiming just one degree off and driving perfectly straight for ten meters. You’d finish about 17 centimeters to the side of the target. The encoders could get the distance exactly right, and the car would still miss.

Our fix was a 3D-printed housing for a scope. With the scope mounted on the car, we could line it up with the exact target point before starting the run.

That’s the part I keep coming back to as the person who wrote the code. I’d spent so much time thinking about how to keep the car on a straight line that I’d overlooked how hard it was to pick the right line in the first place.
