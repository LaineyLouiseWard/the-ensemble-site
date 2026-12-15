---
title: "I simulated handing back quizzes 5,000 times (instead of doing my PhD)"
description: |
  Five ways to hand back 60 marked quizzes, two lecture rooms and 5,000 simulated classes.
pubDate: 'Dec 16 2026 10:00'
featured: true
authors: ["muhammad"]
track: "research"
tags: ['simulation', 'teaching', 'probability']
---

## The problem nobody asked me to solve

I teach two classes of about 60 students, and every so often I hand back about 60 marked quizzes. Sounds trivial. It is not.

**Option A: call out names.** Slow, and I'm still learning to pronounce a lot of the Irish names. Every butchered name costs a repeat, and some dignity.

**Option B: leave a pile on my desk.** Class ends, ~50 people descend on one desk like it's a fish market, and the 10 quizzes belonging to absent students sit there afterwards with names and grades on display. That's a GDPR email waiting to happen (it did happen. Did you get it too? Yeah, that was me. Sorry).

Meanwhile I'd seen those videos simulating airline boarding methods, and my brain went: *what if I just simulated it?* So....I did.

## Building a fake classroom

I turned sketches of my two lecture rooms into a grid of 40 cm squares, one person per square. That's roughly the floor space a person takes in a tight crowd, and it's the standard trick in pedestrian models (Burstedde et al., 2001). Tables and benches are blocked squares; people take the shortest route around them.

<figure>
  <img src="/images/blog/i-simulated-handing-back-quizzes-5000-times/grid.png" alt="A grid of 40 cm squares over the front-left corner of a lecture room, with round tables as blocked squares, seats around them, a door and the lecturer's desk" />
  <figcaption>The front-left corner of room E1.17, as the simulation sees it.</figcaption>
</figure>

Walking speeds come from real measurements: 1.34 m/s on average (Weidmann, 1993), slowed a bit for squeezing past chairs. Students sit at random, 10 of the 60 are absent, and the stack starts shuffled.

## The maths of finding your own quiz

You're handed a shuffled stack of 60. How many sheets do you flick through before you find yours?

The chance yours is on top is 1/60. The chance it's exactly 3rd? The first two must *not* be yours, and the third must be:

**(59/60) × (58/59) × (1/58) = 1/60**

Everything cancels. Same story for every position: your sheet is equally likely to be anywhere.

So, on average, you check the average of 1 to 60. Pair them up: 1 + 60, 2 + 59, 3 + 58... every pair makes 61. Average = 61 ÷ 2 = **30.5 sheets**. For a stack of *n*, it's (n + 1)/2. Nobody ever checks exactly 30.5, but over lots of students and classes that's where it lands.

And when someone pulls their sheet out, the rest is still shuffled, so the next person faces the same maths with one fewer sheet.

Time per search = **3 s to get going + 0.6 s per sheet**. That "check one at a time until you hit it" pattern is a classic serial search from psychology (Treisman & Gelade, 1980). And since everyone reads at their own pace, each fake student gets their own speed.

## Plot twist: splitting the stack doesn't save reading

Obvious idea: split the 60 into 4 stacks of 15. Less to read, right?

| Stack you're handed | Chance yours is in it (if it wasn't in the earlier ones) |
|---|---|
| 1st | 15/60 = 1/4 |
| 2nd | 15/45 = 1/3 |
| 3rd | 15/30 = 1/2 |
| 4th | 15/15 = certain |

On average you read 1.5 wrong stacks in full (22.5 sheets) plus about 8 of the right one. Total: **30.5 sheets**. Exactly the same.

Splitting only helps because several people search *at the same time*. Which is also why it gets chaotic.

## The contenders

1. **One stack, passed along.** What I already do.
2. **Two stacks,** one from each end of the room.
3. **One stack per table.**
4. **Calling names,** and I walk each quiz over.
5. **Pile on my desk** after class.

Each one ran in 500 random classes per room. Five methods × two rooms × 500 = **5,000 classes**. Every method got the *same* 500 classes (same seats, same shuffle, same slow readers), so the differences come from the method, not luck. Simulation people call this "common random numbers" (Law, 2015).

I also checked the code against the maths. Shuffling a stack 200,000 times gave 30.57 sheets on average, against a predicted 30.5.

<figure>
  <img src="/images/blog/i-simulated-handing-back-quizzes-5000-times/one-stack-vs-desk-pile.gif" alt="Animation of two lecture rooms: first one stack of quizzes passed from student to student during class, then everyone crowding the lecturer's desk after class" style="max-width:min(100%,560px);margin-inline:auto;display:block;" />
  <figcaption>My way vs the old way. First, one stack passed along during class (45× speed): one orange dot at a time, quietly. Then the pile on my desk after class (20× speed): the fish market.</figcaption>
</figure>

## Results

The typical class (the median) in my two rooms:

| Method | Time | Teaching I lose | Busy at once |
|---|---|---|---|
| One stack, passed along | 14 min | under 10 s | 1 |
| Two stacks | 9½–10 min | 13–26 s | 2 |
| One stack per table | 5–6 min | 38 s – 1½ min | 8–10 |
| Calling names | 10½–14½ min | all of it | 1–3 |
| Pile on my desk | 5½ min | none (after class) | all 50 |

<figure>
  <img src="/images/blog/i-simulated-handing-back-quizzes-5000-times/three-that-matter.png" alt="Summary card of three methods: pile on my desk takes 5½ minutes with all 50 students busy at once, one stack per table takes 5 to 6 minutes with 8 to 10 busy, and one stack passed along takes 14 minutes with 1 busy, marked as my choice" style="max-width:min(100%,480px);margin-inline:auto;display:block;" />
  <figcaption>The three that matter.</figcaption>
</figure>

**Per table is the fastest during class,** but it's chaos: up to 10 students busy at once, and people getting up 26–31 times to ferry stacks around. **The pile** is just as quick, but it's the fish market, plus leftovers on my desk.

**One stack, passed along, is the slowest,** and I'm sticking with it. It runs quietly in the background while I keep teaching, I lose under 10 seconds, only one student is ever busy, and the leftovers come straight back to me. Slow but invisible beats fast but loud.

## Caveats (because I'm a PhD student and I can't help it)

The walking speeds and grid come from the literature. Room sizes, the 0.6 s per sheet, hand-over times and so on are educated guesses. So I nudged every guess up and down, 40 settings in total. Per table always won on speed in class, and two stacks always beat one. Reading speed matters most: one stack takes anywhere from 9 to 20 minutes depending on it.

Next step: a stopwatch in a real class. Is this overkill for handing back quizzes? Absolutely. Did I learn more about probability than in some actual courses? Also yes.

## Want to poke at it?

- Code, the 72-second video and the plain-English maths: [github.com/mbinarif12/quiz-return-simulation](https://github.com/mbinarif12/quiz-return-simulation)
- [3-page summary (PDF)](https://github.com/mbinarif12/quiz-return-simulation/blob/main/docs/summary-3-pages.pdf)

**References**

- Burstedde, C. et al. (2001). Simulation of pedestrian dynamics using a two-dimensional cellular automaton. *Physica A*, 295, 507–525.
- Law, A. M. (2015). *Simulation Modeling and Analysis* (5th ed.). McGraw-Hill.
- Treisman, A. M. & Gelade, G. (1980). A feature-integration theory of attention. *Cognitive Psychology*, 12, 97–136.
- Weidmann, U. (1993). *Transporttechnik der Fussgänger*. IVT, ETH Zürich.
