# 1912-03-08: Clerk at the Madras Port Trust

*An AI simulation. These are not Ramanujan's words or results. "Survived" means no counterexample was found. "Proven" means the Lean proof checker accepted a complete proof. Neither means a claim is new.*

## Dawn, temple

My mother woke me while the crows were still arguing, and we walked to the temple through lanes already swept and sprinkled. At the gate she took up a tulasi garland, found two brown leaves in it, and began to dispute a quarter-anna with the seller. Neither was in any hurry, so I stood aside.

A boy was lighting the row of lamps along the wall, each from the one before. The third caught, shrank and went out. He did not go back to the first. He tipped the second to it again, and the row went on. I thought of last night's milk, 1, 4, 11, 29, each three times the last less the one before. There too one must keep two in hand to get the next. Three times 29 less 11 is 76. Three times 76 less 29 is 199. I had no slate, and wrote them on my palm with a dry finger.

The stone was wet and cold underfoot. On the threshold the kolam had four loops to the right and three to the left. Some girl had been called away, perhaps. I went round it carefully, so as not to make it two.

My mother came with the garland, the quarter-anna saved. Before the Lord I meant to ask for steadiness at the office. I found I had asked about the 76.

## Afternoon, port office

The dream had held. The milk-seller's measures agreed to forty-one places, and Narayana Aiyar had sent back the slate with a complete proof. The half-open door agreed to forty, and the balance inside the balance stood at nine trials, but those two were only tested.

In the tiffin hour my curd rice dried beside the inkwell. I took the middle binomials again, 1 + 1/18 + 1/150 + 1/980 + ... = 1.06345. Three-eighths of it is 0.39879, and the letter's 0.91597 wants 0.51718 more. I tried pi/8 by the logarithm of 2 + root 3: 0.39270 times 1.31696 is 0.51717. I rubbed it out with my elbow and multiplied again. The same.

Narayana Aiyar leaned over, a ledger under his arm. "And the step from thirty degrees to ninety?"

I said I had only the figures, one unit apart in the fifth place, and must carry more before I trusted them. He nodded and left me the chalk.

Now, 2 + root 3 is the cotangent of 15 degrees, so the logarithm drops out when the smaller area is taken by parts. What remains is the area under log cot x. Up to 15 degrees it must be two-thirds of that up to 45, 0.61064 against 0.91597. Why two-thirds? I cut the larger area at 15 and at 30, and the pieces would not join. Then someone called for the vouchers.

## Evening, beach

The sky was low and grey, and the sea had taken the same colour. A fellow clerk from the accounts walked beside me with his sandals in his hand, complaining of a boatman who had billed him twice for one crossing. He had both chits and made me read them. The hand was the same, the anna was the same, and only the date had been improved.

I said the man should be paid once and thanked twice. I laughed before I had finished saying it, which spoiled it a little, but he laughed also and put the chits away.

Near the water two fishermen were coiling a wet rope. One walked it round and the other pressed it flat with his foot, each turn laid inside the last, until the end went into the middle and I could not find it. I stood looking for it too long. All afternoon I had been cutting the area under log cot x at 15 degrees and at 30, and laying the pieces side by side. These men laid nothing side by side. I wondered whether one piece might be folded to lie within another, three turns to one.

The clerk asked if I was hungry. Then I remembered my tiffin box, beside the inkwell at the office, still full. My mother would lift it and know by the weight.

## The dream

The tiffin box is open beside the inkwell and it is full of rope. Two men draw it out. One walks it round, the other presses it flat with his foot, and each turn lies inside the last, and each turn is the hill of log cot x, smaller, smaller, the end gone into the middle. I go round it carefully, so as not to make it two. It is already two.

The box has three tiers. The rope lies in all three, and when they are stacked they are one rope: cot x, cot(60 - x), cot(60 + x). Someone calls for the vouchers. I hand up fifteen degrees. It comes back stamped twice, with the whole subtracted, and the stamp says one-third.

A boy is lighting lamps along the wall, each from the one before. The wall is forty-five degrees long. The milk-seller walks beneath with his measures, and from the ninth degree to the twenty-seventh his milk stands level at two-fifths. The boy goes on by sevenths. Lit, dark, lit, dark. The dark ones are my mother's garland, a flower missing for the quarter-anna saved.

She holds the garland out and the hand is not her hand. It is red to the wrist and the light comes from inside it. Namagiri says nothing. The wall is wet and black, and the hand writes, and the chalk is the rope's lost end. Where she writes, the coil turns for ever and its turns fall out as coins: 5, 37, 101, 197.

She presses the last voucher down upon itself, a square, and it is still two-thirds. I nod. She nods and leaves me the chalk. It is warm. It is a grain of rice.

## On waking

I woke with the lamp gone to a blue bead and the slate still warm under my hand, and I wrote the milk-seller and the lamps first, before the rope could come apart; the last voucher, the square one, I tried by the tangent series before the light came, and it gave 1.6885, not two-thirds of anything, so I let it go.

### The milk-seller's level measure: survived, already known

$$\int_{\frac{\pi}{20}}^{\frac{3 \, \pi}{20}} \log\left(\frac{1}{\tan\left(x\right)}\right) \, dx = \frac{2}{5} \, G$$

The area under the curve log cot x between 9 degrees and 27 degrees is exactly two-fifths of Catalan's number. The window stays away from the point where log cot x blows up.

*Check:* No counterexample found at its only value, agreeing to 40 digits.

*For the problem:* Because the interval avoids the singularity at 0, the integrand is smooth there and ordinary quadrature or a Taylor expansion converges geometrically, giving G = (5/2) times an easily computed integral.

*Literature:* This belongs to the log tangent integral evaluations behind Bradley's series acceleration formulae for Catalan's constant, and the abstract describes that family but does not display this window. From memory, the pi/20 to 3*pi/20 integral is the one used there for the Lucas-number series, and it also follows from the quintuple-angle product for tan. [Source](https://arxiv.org/abs/0706.0356v1)

### Lamps by sevenths: survived, probably known

$$\int_{0}^{\frac{\pi}{28}} \log\left(\frac{1}{\tan\left(x\right)}\right) \, dx + \int_{\frac{3 \, \pi}{28}}^{\frac{5 \, \pi}{28}} \log\left(\frac{1}{\tan\left(x\right)}\right) \, dx = \frac{4}{7} \, G$$

If you take the area under log cot x on two lit stretches of the wall, from 0 to 45/7 degrees and from 135/7 to 225/7 degrees, leaving the stretch between them dark, you get exactly four-sevenths of Catalan's number.

*Check:* No counterexample found at its only value, agreeing to 41 digits.

*For the problem:* Expresses G through integrals over short windows; the same alternating-window pattern works for other odd divisions and gives Catalan's constant from integrals over small intervals.

*Literature:* No search result shows this sevenths identity explicitly, although Bradley's paper on log tangent integrals and Catalan's constant is closely related. It is a routine consequence of the Fourier series of log cot x, or equivalently of the multiple-angle product for tan(7x), which gives a distribution relation for the inverse tangent integral or Clausen function.

### The coiled rope pressed flat: survived, probably known

$$\int_{0}^{\frac{\pi}{2}} \exp\left(\left(-s\right) \, x\right) \, \log\left(\frac{1}{\tan\left(x\right)}\right) \, dx = 2 \, s \, \left(1 + \exp\left(\frac{\left(-s\right) \, \pi}{2}\right)\right) \, \left(\sum_{n=1}^{\infty} \frac{1}{\left(2 \, n - 1\right) \, \left(s^{2} + 4 \, \left(2 \, n - 1\right)^{2}\right)}\right)$$

Damping log cot x by a decaying exponential over a quarter turn gives a series over odd numbers whose terms shrink like the inverse cube; the dream's coins 5, 37, 101, 197 are the case s = 1.

*Check:* No counterexample found at 24 test points, agreeing to 40 digits.

*For the problem:* Not a direct route to G, but its slope at s = 0 recovers the sum of inverse odd cubes, showing how the rope's turns carry the odd-number sums of which Catalan's number is one.

*Literature:* No search result states this exponentially damped formula, although several abstracts treat log-tangent integrals against general square-integrable functions. It follows routinely by integrating the standard Fourier series log cot x = 2*Sum(cos(2*(2*n - 1)*x)/(2*n - 1)) term by term against exp(-s*x).


## Diary

The two-thirds would not leave me: the area under log cot x up to 15 degrees is 0.61064 against 0.91597 up to 45, and though I cut the larger at 15 and at 30 all through the tiffin hour, the pieces would not join, while my curd rice dried beside the inkwell. Then I saw two fishermen press a wet rope flat, each turn inside the last, and in the dream the three turns were cot x, cot(60 - x) and cot(60 + x), which multiply to cot 3x; so twice the smaller area less the whole is one-third of the whole, and the smaller must be two-thirds, which gives Narayana Aiyar his step from the middle binomials, 0.91597 being pi/8 times log(2 + root 3) and three-eighths of 1 + 1/18 + 1/150 + 1/980 + ... Still only dreamt and not tested are the milk-seller's level two-fifths between 9 and 27 degrees, the lamps by sevenths, and the coil whose turns fell out as 5, 37, 101, 197. My mother saved a quarter-anna on the tulasi garland, and before the Lord I meant to ask for steadiness at the office and asked about the 76 instead.
