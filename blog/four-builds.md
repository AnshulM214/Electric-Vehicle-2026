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

When the kit finally arrived, we upgraded the encoders so we could measure wheel movement more precisely. In [an early Tektite sketch](../rotev.ino), I multiplied each wheel’s change in angle by its radius, averaged the two distances, and added that to a running total.

```cpp
float avgDist = (distRight + distLeft) / 2.0;
distanceTraveled += avgDist;
```

That told me how far the car had driven. But if the car curved out to pass between the bonus cans and came back to the centerline, it had to drive farther than the straight-line distance to the target.

### Where I ran into trouble with waypoints

My first idea for the bonus run was to pick ten points along the route and have the code fill in the path between them. On paper, I could put a waypoint right in the middle of the gap between the cans. The tricky part was figuring out which way the car would be facing when it got there.

Say the car was a little late turning toward the gap. It could still reach the midpoint, but now it might be pointing toward one of the cans. By the time it straightened out, it could already be off course for the next waypoint. Small errors could carry over from one turn to the next.

I tried simplifying that down to [one sideways target](../rotev.ino). That made it easier to tell the car how far over to go, but I still needed it to come back to the centerline after the cans. I wanted the car to be parallel to the centerline as it passed through the gap, with the turn back starting just after that.

### What I changed for States

In [my final code for States](../RotEv2/RotEv2.ino), I kept the wheel average and used the heading from the gyro to split each bit of movement into forward and sideways travel.

```cpp
distCm += dCenter;
xCm += dCenter * cosf(headingMid);
yCm += dCenter * sinf(headingMid);
```

Now I could see how far the car had driven (`distCm`), how far down the course it had gotten (`xCm`), and how far to the side it was (`yCm`). I used that forward distance to decide which way the car should be pointing. A sine curve gave me a smooth turn toward the gap, a heading of zero at the halfway point, and a turn back toward the centerline. Right at the cans, the car was supposed to be as far sideways as it would ever get while pointing straight down the course.

If the car was too far left or right of the planned curve, the code adjusted the steering. I capped that correction so one big miss couldn’t trigger a sharp turn. I also calculated the length of the curve so I could account for the extra distance when setting the speed.

### Aiming before the run

My code still took one thing for granted. When I set the starting angle to zero, was the car actually pointing at the target?

Imagine aiming just one degree off and driving perfectly straight for ten meters. You’d finish about 17 centimeters to the side of the target. The encoders could get the distance exactly right, and the car would still miss.

Our fix was a 3D-printed housing for a scope. With the scope mounted on the car, we could line it up with the exact target point before starting the run.

That’s the part I keep coming back to as the person who wrote the code. I’d spent so much time thinking about how to keep the car on a straight line that I’d overlooked how hard it was to pick the right line in the first place.
