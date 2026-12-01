// Transcribed from the user's textbook photographs, pp. 74–77.
// **bold**, {blue}, and ==highlight== preserve the original emphasis.
export const liesParagraphs = [
  `Lying is sometimes viewed as an entirely negative phenomenon, and you will often hear people **simplistically**¹ say that they “hate liars.” But in fact, lying is completely natural, and we all do it because it serves many different purposes—some crucial to our survival, others to the functioning of our relationships and societies.`,
  `We only need to look at the natural world to understand that {distorting} the truth is not as **perverse**² as it might seem. Killdeer—a type of bird—will often pretend to be injured to appear to be an easy meal, a skill they use to distract animals from their vulnerable eggs before safely flying away. We might like to think we are better than animals, but humans begin lying early, and research has shown that most of us know that it can benefit us by the time we reach six months old. By this stage, we have learned that pretending to cry or laugh guarantees us the attention of our parents. After this, older children tend to experiment with less {rational} lies: most of us can remember telling a lie at school that now seems entirely **pointless**³. ==In fact, this is part of a learning process, and before long, we can {evaluate} which lies are of genuine benefit—and which will be believed.==`,
  `A large part of this learning curve is understanding that usually, lying is more trouble than it is worth. However, studies have shown that adults continue to do it throughout their lives, often using lies to “save face”: to hide mistakes or weaknesses and {maintain} their valuable sense of pride and **dignity**⁴. Others casually lie to impress others, make connections, or build friendships: using lies as a kind of social lubricant that allows a smoother, more comfortable passage through life. For the majority of lies told, we have special names, such as “white lies,” “fibs,” or “bending the truth.” These are lies that most of us would not only consider harmless but sometimes regard as an act of kindness: “This soup is delicious!” “Your painting is really great!”`,
  `Of course, more serious lies are told to {manipulate} others, hide terrible crimes, or gain unfair advantages, but these are rare. Recent US studies have revealed that the most common place to lie is the workplace, where lies are {predominantly} used to get us out of responsibilities: common excuses include feeling unwell, family emergencies, and doctor’s appointments. Psychologically speaking, this is probably done to avoid overwhelming and unhealthy levels of stress or pressure. Of more than 1,000 Americans surveyed, only twenty-seven percent **regretted**⁵ having lied like this at work. Fundamentally, we think of our jobs as financial transactions, so, unlike with our personal relationships, we seem not to experience such a strong sense of guilt when we lie at work.`,
  `Besides being a moral issue, lying also creates stress, which is created from our limbic system (the part of our brain that produces feelings of anxiety). Normally, this anxiety would dissuade a person from telling larger lies. However, there are those who lie habitually: **compulsive**⁶ or **pathological**⁷ liars cannot help but lie. In 2001, a Spanish woman in her twenties claiming to be called Tania Head said she had escaped from the World Trade Center during the terrorist attacks and also claimed to have been dating someone who had died there. She even went so far as to lead the Survivors’ Network. However, not a word of her story was true, and once her lies were exposed, the {media} attacked her. Yet even though her lies were indeed deeply {inappropriate}, perhaps we would do better to think of Ms. Head as unwell or desperately trying to compensate for something important missing from her life. She had slipped to the far, lonely end of a **spectrum**⁸ that, in truth, we are all on.`,
  `Most of us lie less as we age because we learn it is not worth the stress, and we become more comfortable with who we are and with responsibilities we may not really want. But at almost every age, we rely on our ability to briefly “turn off” the truth and say, “Yes, that haircut really suits you.”`,
];

export const liesVocabulary = [
  ['simplistically', 'adv.', 'in a way that makes something seem less complicated or simpler than it is'],
  ['perverse', 'adj.', 'the opposite of what is usually expected; abnormal or unreasonable'],
  ['pointless', 'adj.', 'having no purpose; a waste of time'],
  ['dignity', 'n.', 'the quality of a person which makes others respect them or makes them respect themselves'],
  ['regret', 'v.', 'to feel sad or disappointed over something that has happened or been done'],
  ['compulsive', 'adj.', 'doing something a lot and being unable to stop doing it'],
  ['pathological', 'adj.', 'describing a person who is unreasonable and unable to control part of their behavior'],
  ['spectrum', 'n.', 'a range of different positions, opinions, etc., between two extreme points'],
];

export const liesQuestionSets = [
  {number: 1, pages: '76', questions: [
    {prompt: 'According to paragraph 2, how do killdeer lie?', options: [
      'They fly away from their nests to lead animals to other birds’ eggs.',
      'They act as if they are hurt to encourage animals to follow them.',
      'They pretend that other animals have already taken their eggs.',
      'They fly like they are injured to stop animals from eating them.',
    ]},
    {prompt: 'In paragraph 3, all of the following reasons for lying are mentioned EXCEPT _____.', options: [
      'to trick people into lending us money',
      'to cover up things we have not done correctly',
      'to build relationships with other people',
      'to stop other people from feeling unhappy',
    ]},
    {prompt: 'According to paragraph 4, how are lies told at work different from other lies?', options: [
      'They are not told for selfish reasons.',
      'They are believed more often.',
      'People use them to hide mistakes.',
      'People don’t feel as bad about them.',
    ]},
    {prompt: 'According to paragraph 5, what lie did Tania Head tell?', options: [
      'She deceived her family about being involved in a well-known disaster.',
      'She lied about having a family member involved in a terrible accident.',
      'She said she was present when a world-changing event occurred.',
      'She said her family was killed when a terrorist attack took place.',
    ]},
    {prompt: 'According to paragraph 6, why does our relationship with lying change?', options: [
      'We better understand our personalities and learn to deal with unwanted tasks.',
      'We get better at managing our time and dealing with multiple tasks.',
      'We worry less about people’s feelings, so we lie more easily and more often.',
      'We learn to accept jobs we don’t want because they can improve our abilities.',
    ]},
  ]},
  {number: 2, pages: '77', questions: [
    {prompt: 'Which statement best restates the highlighted sentence in the passage?', options: [
      'Telling pointless lies teaches us to recognize when others are lying to us.',
      'Telling pointless lies helps us learn which lies are useful and convincing.',
      'Telling irrational lies teaches us about why lying is usually a bad idea.',
      'Telling irrational lies allows us to assess which lies are more believable and genuine.',
    ]},
    {prompt: 'In line 19, the word *casually* is closest in meaning to _____.', options: [
      'informally', 'disgustingly', 'carelessly', 'constantly',
    ]},
    {prompt: 'In paragraph 3, why does the author write, “This soup is delicious!”?', options: [
      'To give an example of a lie that is morally wrong to tell',
      'To illustrate a lie that could harm a person’s reputation',
      'To show the reader that some lies are well-intentioned',
      'To make it clear that we are most likely to lie at home',
    ]},
    {prompt: 'In line 11, the word *this* refers to _____.', options: [
      'a time when we trick our parents',
      'a time when we tell pointless lies',
      'a time when we imitate animals',
      'a time when we learn what a lie is',
    ]},
    {prompt: 'What can be inferred from paragraph 5?', options: [
      'Tania Head has recovered and is living a satisfying life.',
      'The media did not focus on Head’s motives for lying.',
      'The people who attacked Tania Head now regret their actions.',
      'Tania Head’s story shows us why lying is now common.',
    ]},
  ]},
];
