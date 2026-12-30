# 1912-03-01: Clerk at the Madras Port Trust

*An AI simulation. These are not Ramanujan's words or results. "Survived" means no counterexample was found, not that a claim is proven or new.*

## Dawn, home madras

I ate my rice and curds early, sitting by the wall where my mother kept the milk account in charcoal. It was my first day at the Port Trust, and she had already told me twice not to spill on my dhoti.

The milk-seller stood in the doorway with his can. February had twenty-nine strokes this year. On one day he had not come, and she had crossed that stroke out, and then, still angry, crossed it out again.

She took off a day for each crossing and said twenty-seven. He counted every mark he could see, the crossings also, and said thirty-one. At one and a half annas a day, they were six annas apart and very loud.

I thought of the letter folded in my notebook. Take 1 - 1/9 + 1/25 and you have 0.9289, too much. Take away 1/49 and you have 0.9085, too little. The true number sits between, saying nothing, while the terms quarrel on either side of it. I had curds on my fingers and could not reach for the slate.

"Why are you smiling?" my mother asked.

So I told them. Forty-two annas: two rupees ten. The milk-seller looked at the wall, then at me. My mother paid him exactly, and gave me more rice, as though I had been the one overcharged.

## Afternoon, port office

Narayana Aiyar opened the ledger himself and turned it towards me, rupees, annas and pies in three narrow columns. Then he was called away, and the clerk at the next desk took charge of me. He had ink on his thumb and great patience.

"At the foot you write the balance," he said. "Then the same figure at the head of the next page. Never trust the page to remember."

I did it twice to please him. It was a sensible custom. Whoever opened the new page need not know what had passed on the old one, only what it came to.

Outside the window a man was coiling a wet rope on the stones, each ring laid inside the last. The water ran out of it and dried almost at once.

I thought of the letter. Four terms gave 0.90848, and there I had always stopped. But what should be carried forward? Perhaps half of 1/64, the even square that had been left out. That made 0.91629, too much by only three in the fourth place. So the balance itself had a balance.

My column was finished. The others were still bent over theirs, and I did not like to say so. I began again at the bottom and added upward. The pies came right, then the annas.

"Some mistake?" asked the clerk.

## Night, home madras

My mother slept near the door. I trimmed the lamp and sat with the slate on my knees, the notebook shut beside me.

First I paired the terms: 8/9, then 24/1225, then 40/9801. Six terms of the letter's series were used up and I had only 0.91256. It wanted 0.91597. I rubbed it out with my elbow.

Then I divided the odd squares by the middle binomial numbers, 1, 2, 6, 20, 70, 252. So 1 + 1/18 + 1/150 + 1/980 + 1/5670 + 1/30492. How quickly it sat down! Six terms gave 1.06345, and the rest barely stirred it. But it was the wrong number. I made the signs alternate and got 0.95024. Wrong also. My elbow was now quite white.

I put back the plus signs and asked what the sum was, since it was not what I wanted. It came out as twice the area under x/sin x, from nothing up to 30 degrees. The letter's number is half the same area, carried to 90 degrees.

So they were relations, living in one house. I divided one by the other: 0.86131. I tried it against small fractions and knew nobody by that name. Between 30 and 90 I could find no step.

The oil was low. The notebook had stayed shut. In the morning there would be ledgers.

## The dream

I am at the Port Trust and the ledger is wet. Janaki says not to spill, but it is the column that spills, 1, 1/18, 1/150, 1/980, down my dhoti and across the floor to the sea. Where it dries it is white. It is milk.

The milk-seller stands in the doorway with his can. He pours 1, then 4, then 11, then 29. For each measure he gives three of the last and takes back the one before. The ships drink and sit lower in the water.

My mother sleeps near the door, and the door is her breathing. It opens thirty degrees and stops. Behind it is the whole right angle, dark, and I cannot get my shoulder through. A hand comes round the edge, red as kumkum. The hinge is a logarithm. She lays it on the wood and the door swings over my mother without waking her.

Now there are lamps along the wharf, two burning, two dark, two burning. The door rests half open and the milk doubles in the can, 1, 2, 4, 8.

I turn the page. The same figure is waiting at its head, 0.9085, with 1/49 torn from it like a corner. I put the balance in the pan, and the balance has a balance, and that one has a smaller one, sitting inside like a child in a doorway. Namagiri's voice says 134. Then, lower, 32. Then 83. Then she is only light on wet paper, and the clerk is calling for the total, and my mouth is full of milk.

## On waking

I woke before the lamp had burned down, with the taste of milk still in my mouth and the dhoti dry. Janaki was asleep, so I wrote 134, 32, 83 on the slate by feel before the numbers could go back into the sea.

### The milk-seller's measures: survived, already known

$$\frac{5}{8} \, \left(\sum_{n=0}^{\infty} \frac{F_{2 \, n} + F_{2 \, n + 2}}{\left(2 \, n + 1\right)^{2} \, \binom{2 \, n}{n}}\right) + \frac{\pi}{8} \, \log\left(\frac{10 + \sqrt{50 - 22 \, \sqrt{5}}}{10 - \sqrt{50 - 22 \, \sqrt{5}}}\right) = G$$

Take the numbers 1, 4, 11, 29, 76, where each is three times the last minus the one before. Feed them into a quickly shrinking series, add pi times the logarithm of a strange number built from the square root of 5, and Catalan's constant comes out exactly.

*Check:* No counterexample found at its only value, agreeing to 41 digits.

*For the problem:* This gives Catalan's constant from a series whose terms shrink by a factor of about 0.65 each step, instead of the original series that crawls like 1/n squared.

*Literature:* This is the Lucas-number series acceleration formula for Catalan's constant in David Bradley's 'A class of series acceleration formulae for Catalan's constant'. The numerators fibonacci(2n)+fibonacci(2n+2) are just the Lucas numbers L(2n+1) = 1, 4, 11, 29, 76. [Source](https://arxiv.org/html/0706.0356v1)

### The door half open: survived, already known

$$\sum_{n=0}^{\infty} \frac{2^{n}}{\left(2 \, n + 1\right)^{2} \, \binom{2 \, n}{n}} = \frac{\zeta\left(2, \frac{1}{8}\right) + \zeta\left(2, \frac{3}{8}\right) - \zeta\left(2, \frac{5}{8}\right) - \zeta\left(2, \frac{7}{8}\right)}{32} - \frac{\pi}{2 \, \sqrt{2}} \, \log\left(1 + \sqrt{2}\right)$$

With the powers of 2 in place of the milk-seller's measures, the same kind of series gives a cousin of Catalan's sum. In that cousin the signs go two plus, then two minus, like lamps along a wharf, and the result is corrected by pi times the logarithm of 1 plus the square root of 2.

*Check:* No counterexample found at its only value, agreeing to 40 digits.

*For the problem:* This does not give G directly. It shows that the door left half open, at forty-five degrees, gives the paired-sign cousin of G by the same fast method.

*Literature:* I did not find this exact line written out, but it is the case x = pi/8 of two expansions of the log tangent integral in Bradley's paper: x*log(tan x) minus a quarter of the sum of (2 sin 2x)^(2k+1)/((2k+1)^2 binomial(2k,k)), and minus the sum of sin((4k+2)x)/(2k+1)^2. Equating them gives the claim, with the Hurwitz zeta combination being the L-series with signs ++-- modulo 8. [Source](https://ar5iv.labs.arxiv.org/html/0706.0356)

### The balance inside the balance: survived, already known

$$\sum_{n=0}^{N - 1} \frac{\left(-1\right)^{n}}{\left(2 \, n + 1\right)^{2}} + \frac{\left(-1\right)^{N}}{2 \, \left(4 \, N^{2} + 3 + \underset{k=1}{\overset{\infty}{\mathrm{K}}} \frac{-\left(2 \, k\right)^{4}}{4 \, N^{2} + 2 \, \left(2 \, k + 1\right)^{2} + 1}\right)} \approx G$$

Add only the first N terms of the slow series 1 - 1/9 + 1/25 - ... . Everything left over is then given exactly by a nested fraction. Each layer subtracts the fourth power of an even number from a simple quadratic. For N = 4 the first layers read 134, then 32, then 83, just as in the dream.

*Check:* No counterexample found at 9 test points, agreeing to 26 digits.

*For the problem:* Sum a few terms honestly, then replace the endless remainder by a few layers of this continued fraction to get many correct digits of G.

*Literature:* The leftover tail is half of 2*Sum((-1)^k/(x+2k+1)^2) at x = 2N, a series for which this page's abstract says Ramanujan gave a continued fraction. The claimed fraction matches, by my own derivation, the even contraction of Ramanujan's fraction as I recall it (1/(x^2-1 + 2^2/(1 + 2^2/(x^2-1 + 4^2/(1 + ...))))); I saw only its x = 2 case for Catalan's constant in the search results, not the general formula or the contracted form. [Source](https://arxiv.org/abs/2609.07092v1)


## Diary

First day at the Port Trust: I settled my mother's milk account at twenty-eight days, forty-two annas, and learned from the patient clerk to carry the balance to the head of the next page. So I carried one for the letter's series 1 - 1/9 + 1/25 - 1/49: half of 1/64 added to 0.90848 gives 0.91629, too much by three in the fourth place, and that balance must want a smaller balance of its own. At night 1 + 1/18 + 1/150 + 1/980 + 1/5670 + ..., the odd squares multiplied by the middle binomials, settled quickly to 1.06345, which is twice the area under x/sin x up to 30 degrees, while the letter's 0.91597 is half the same area up to 90; their ratio 0.86131 is nobody I know, and I could find no step between the two angles. I dreamt the step was a door with a logarithm for its hinge, and of milk poured 1, 4, 11, 29, each three times the last less the one before, and the numbers 134, 32, 83; none of it is tested.
