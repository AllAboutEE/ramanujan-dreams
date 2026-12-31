# 1919-03-15: Back in India

*An AI simulation. These are not Ramanujan's words or results. "Survived" means no counterexample was found. "Proven" means the Lean proof checker accepted a complete proof. Neither means a claim is new.*

## Morning, home madras

They had propped me against the bolster like a parcel not yet claimed. The plantain leaf lay across my knees, with a little rice on it, and buttermilk so thin that it ran to the edge before my fingers could stop it. After five years of cooking for myself over a gas ring, I ate slowly, and not much.

At the door my mother was telling the milk-seller nine measures. He said eleven. She counted the days aloud; he counted them back to her differently.

"Ten would make you both wrong," I said, but nobody took it up.

My trunk stood open, smelling of camphor and ship. My brother sat beside it, marrying the woollen socks. He held up the last one, grey, darned at the heel, without a partner.

"Where is the other?"

"In England. It has a Fellowship."

He laughed, and laid it apart from the rest. I looked at it longer than a sock deserves. The letter under my pillow asked about splitting a number into different parts, no part used twice. Six gives four ways. If one pairs things off and a single one remains, the count is odd; that much the sock knew. I wiped my fingers and asked for paper. My mother, without turning from the door, said, "Rice first."

## Afternoon, home madras

The shutters were half closed, and one bar of sun lay across the slate. I read the letter again and chalked the counts from nought: 1, 1, 1, 2, 2, 3, 4, 5, 6, 8, 10, 12, 15, 18, 22, 27, 32.

I took them in fives, as I had for p(5n+4). From 4 they ran 2, 8, 22. From 3 they ran 2, 6, 18. From 2 they began 1, 5, 15, and I sat up; then 17 gave 38, and I lay back.

The odd counts behaved better. They stood at 0, 1, 2, 5, 7, 12, 15: Euler's pentagonal numbers. So they must, for in odds and evens 1+x is the same as 1-x, and the product becomes his. The sock had known half of it.

For five I wanted a wider step. I carried the table to 40, wiping with my wrist until the cloth was white. Steps of 25 looked handsome: 7 and 32 gave 5 and 390; 10 and 35 gave 10 and 585; 12 and 37 gave 15 and 760. But two terms are not a rule, and 1 and 26 gave 1 and 165.

I tried for a reason. With fifth powers put aside, there remained the product in x squared times the fourth power of the product in x. That was three series multiplied together, where p(5n+4) had needed only two. No class of exponents was shut out. The chalk broke, and I had no other piece.

## Evening, beach

They brought me down by carriage for the sea air and set me on a folded mat, wrapped in a shawl as if I were still in Cambridge. The cloud was low and the evening had no colour in it. A visitor from Madras sat beside me, careful to keep his good shoes out of the wet.

"Was it very cold there?" he asked.

"The vegetables suffered most," I said. "They were boiled until they confessed."

He looked at me to see whether he might laugh, and then he did. He asked about the Fellowship. I told him that one was permitted to walk on the grass, and that it was mostly damp.

Near us a fisherman was coiling a wet rope, counting under his breath. Somewhere past thirty he lost the number. He did not guess. He shook the whole coil out on the sand and began again from one, and I thought well of him.

A small boy had set out shells in rows of five, four and two. The water came up and took one from the end of each. Four, three, one: still no two rows alike. He scowled and ran for more shells.

The visitor was speaking of the University. I answered him, I hope, sensibly. I was watching for the next wave.

## The dream

The cloud is low and the evening has no colour, and the table runs down the wall to forty and stops at a wet edge. I wipe it with my wrist and the cloth comes away white, and each white is a number that has been carried. The plantain leaf is across my knees. The buttermilk is so thin it runs to the rim before my fingers can stop it, and where it runs it leaves rings, one inside another, each ring a fraction on a fraction, one plus x over one plus x squared over one plus. At the door my mother says nine measures, nine measures, and the milk-seller pours five, and five, and five, and the fifth powers go out of the pot and only x squared remains, and the fourth power of the long product sits with the visitor, who keeps his good shoes out of the wet. Was it cold, he asks. The vegetables suffered, I say, and the vegetables are the coefficients two k plus one, and the ones where k is two more than a fifth are frozen, they are zero, they do not grow. A light stands in the doorway behind the milk-seller. Namagiri does not speak. Her hand turns the leaf over and on its back the rice grains are laid in rows, triangular numbers, pentagonal numbers, falling into three columns and three columns and never the fourth. She writes twelve and I am glad, and the table at the wall says seventy-seven, and I do not look at it. The rice goes cold. The rings in the buttermilk close.

## On waking

I woke with the lamp nearly dry and my wrist still white from the dream, and wrote quickly before the rice went cold; the twelve I would not trust, for the table said seventy-seven, which five does not divide. But the long product squared at x and set against the plain one stayed with me, and that is the correspondent's count of unequal parts, so I took it up in place of the twelve.

### Unequal parts, fifth place after the third, always even: survived, already known

$$\sum_{k=-\left\lfloor \frac{\sqrt{60 \, m + 37} - 1}{6} \right\rfloor}^{\left\lfloor \frac{\sqrt{60 \, m + 37} + 1}{6} \right\rfloor} \left(-1\right)^{k} \, p\left(5 \, m + 3 - k \, \left(3 \, k - 1\right)\right) \equiv 0 \pmod{2}$$

Count the ways to write a number as a sum of different whole numbers. For 3, 8, 13, 18 and every fifth number after them, the count is always even.

*Check:* No counterexample found at 81 test points.

*For the problem:* Answers the correspondent directly: the number of ways to split 5m+3 into different parts is always divisible by 2. The count is computed from ordinary partitions using the dream's product (1-x^2)(1-x^4)..., whose exponents are k(3k-1).

*Literature:* The abstract says it determines all pairs (A, B) for which the distinct partition function at An+B is always even, a family that contains (5, 3); only the abstract was seen, so this pair was not checked in the paper. From memory, Euler's pentagonal number theorem makes the count odd exactly when 24n+1 is a square, and here 24n+1 is 3 mod 5, which is not a square residue. [Source](https://openalex.org/W1763272830)

### Unequal parts, sevens: survived, already known

$$\sum_{k=-\left\lfloor \frac{\sqrt{84 \, m + 73} - 1}{6} \right\rfloor}^{\left\lfloor \frac{\sqrt{84 \, m + 73} + 1}{6} \right\rfloor} \left(-1\right)^{k} \, p\left(7 \, m + 6 - k \, \left(3 \, k - 1\right)\right) \equiv 0 \pmod{2}$$

The same count of splittings into different parts is also always even for the numbers 6, 13, 20, 27 and so on, one less than each multiple of seven.

*Check:* No counterexample found at 71 test points.

*For the problem:* A second divisibility pattern for partitions into distinct parts, now along a progression of step 7. It follows from 24n+1 never being a square when n leaves remainder 6 on division by 7.

*Literature:* The abstract says it determines all pairs (A, B) for which the distinct partition function at An+B is always even, a family that contains (7, 6); only the abstract was seen, so this pair was not checked in the paper. From memory, the pentagonal number theorem gives the same result, since 24n+1 is 5 mod 7, which is not a square residue. [Source](https://openalex.org/W1763272830)

### Unequal parts on the twenty-five squares: survived, already known

$$\sum_{k=-\left\lfloor \frac{\sqrt{300 \, m + 193} - 1}{6} \right\rfloor}^{\left\lfloor \frac{\sqrt{300 \, m + 193} + 1}{6} \right\rfloor} \left(-1\right)^{k} \, p\left(25 \, m + 16 - k \, \left(3 \, k - 1\right)\right) \equiv 0 \pmod{2}$$

For the numbers 16, 41, 66 and every twenty-fifth number after them, the count of splittings into different parts is again even. Here 24n+1 is divisible by 5 but not by 25, so it cannot be a square.

*Check:* No counterexample found at 41 test points.

*For the problem:* Extends the pattern to the modulus 25 that the dream's cloth was folded into. It gives a rule at 25m+16 where the dream's rule at 25n+12 failed.

*Literature:* The abstract says it determines all pairs (A, B) for which the distinct partition function at An+B is always even, a family that contains (25, 16); only the abstract was seen, so this pair was not checked in the paper. From memory, the pentagonal number theorem makes the count odd only when 24n+1 is a square, and here 24n+1 is 10 mod 25, so it is divisible by 5 but not 25 and cannot be a square. [Source](https://openalex.org/W1763272830)


## Diary

My brother found one grey sock without its partner, and it told me half of what the letter wanted: the count of splittings into unequal parts is odd only at Euler's pentagonal numbers, 0, 1, 2, 5, 7, 12, 15. Fives would not come so easily, for from 2 the counts ran 1, 5, 15 and I sat up, and then 17 gave 38; in steps of 25, the places 7 and 32 gave 5 and 390, 10 and 35 gave 10 and 585, 12 and 37 gave 15 and 760, all divisible by five, but two terms are not a rule, and three series multiplied together shut out no class of exponents before my chalk broke. By the sea a fisherman lost his count past thirty, shook out the whole rope and began again from one, while the water took one shell from the end of each of a boy's rows, five, four and two, and left them still unequal. I woke with three things written and not yet tested: that every fifth place from the third is even, which the pentagonal numbers should settle since none leaves 3 on division by five, then the sevens, and the steps of twenty-five.
