import fs from 'node:fs'
const load=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url)))
const {photos,orbit}=load('./albums.json')
const {underground,keepsake}=load('../slides/posts.json')
export const store={Kindle:'https://www.amazon.com/dp/B0HTK7MTTF',Paperback:'https://www.amazon.com/dp/B0HP8L5YHB','Apple Books':'https://books.apple.com/us/book/sparrow/id6847891972'}
export const groups=[
 ['meet','Four short films','Pick a story to watch. Each film has a cover and separate captions for Instagram, TikTok and Facebook.'],
 ['sample','Invite readers to try the book','Show the author, the world and the book itself. Give interested readers a direct way to sample it.'],
 ['share','Give readers something to share','Invite someone to name a place, start a discussion or nominate the book for a club.'],
 ['story','Follow up with a Story','Run the poll after Four names. Share the sample card the following day, while people still remember the question.']
]
export const posts={}
const by='Sparrow by Dan English · ColonyX'
function add(id,group,title,asset,alt,long,short,why,options={}){
 const reel=typeof asset==='number',story=group==='story',wide=id==='orbit'
 const slides=reel?[]:typeof asset==='string'?[[asset,title,alt]]:asset.slides
 const format=reel?'Reel · '+asset+' seconds':story?'Story · 9∶16':wide?'4 widescreen stills':slides.length>1?'Carousel · '+slides.length+' slides':'Photo · 4∶5'
 const href=reel?id+'.mp4':slides.length===1?asset:asset.archive
 const thumb=reel?id+'.jpg':slides[0][0]
 const post={group,title,format,slides,alt:alt||slides[0][2],why,href,thumb,reel,story,wide,...options}
 const closing=options.buy?'Choose an edition.':'Read a sample.'
 const handoff=options.link?'\n\n'+closing+' '+store[options.link]:''
 const sign='\n\n'+by
 post.captions=story?{'Sticker text':short,'Follow-up':long}:{
   Facebook:long+sign+handoff,
   Instagram:short+sign+(options.link?'\n'+(options.buy?'Find the paperback or ebook':'Read the opening pages')+' through the link in my profile.':'')+'\n\n'+(options.tags||'#SciFiBooks #Bookstagram')
 }
 if(reel)post.captions.TikTok=options.tiktok+sign+'\n#BookTok #SciFiBooks'
 if(wide)post.captions={Facebook:post.captions.Facebook,Newsletter:short+sign+'\n'+store['Apple Books']}
 posts[id]=post
}
add('four-names','meet','Four names',16,'A child counts the days until Mom comes home. Rockets wait on the pad. The light catches the last of four names carved in stone. It reads Janet. Dad can send her one message.',
'Janet went to Illinois to take care of her brother. She expects to be home in two weeks.\n\nThis morning her husband learned he has four days to get their children on the road to Houston. From there, they’re leaving Earth for good.\n\nHe has permission to send Janet one message. What’s the first sentence?',
'Eric carved all four names into the rock. Dad had promised they’d wait for Mom.\n\nNow Dad gets one message to tell her the departure date has changed. Write his first line.',
'Ask for the first line of David’s message. Let readers answer before you tell them what you would write.',{link:'Kindle',tiktok:'Your wife is due home in 14 days. You leave in 4. You’re allowed one message. What do you type first?',tags:'#Bookstagram #SciFiBooks #BookClubReads'})
add('inside-job','meet','Mile 208',16,'Fresh tire tracks curve away through blowing sand. Thirty school buses head into a dust storm. At mile 208 the order comes to pull over. An explosion erupts behind the buses.',
'The scout car reports an empty road. From the first of thirty school buses, Lieutenant Rizzo can see tire tracks turning off into the desert.\n\nHe calls it in. His commander wants every bus to pull over. Right here.\n\nYou’re sitting beside the driver. What do you tell him?',
'The wind is filling in the tire tracks. Whoever turned off the road can’t be far away.\n\nThen the order comes to stop all thirty buses. Would you give that order to the driver?',
'Post a week after Four names, at the same time. See which story sends more readers to the sample.',{link:'Kindle',tiktok:'Thirty buses full of civilians. Fresh tracks where the scouts saw no traffic. Your commander tells you to pull over. Do you?',tags:'#ThrillerBooks #SciFiBooks #Bookstagram'})
add('silence','meet','The silence',16,'The lights go out in an underground corridor. The hum cuts out. Two thousand people rely on the vents, and the vents have stopped. Blue emergency lights lead to a child’s toy rabbit.',
'You can sleep through a fan running all night. Then the power goes out and you’re wide awake.\n\nThat’s how Janet knows something is wrong. The fans she listens for move air for two thousand people underground.\n\nWhat sound in your house would you notice the instant it stopped?',
'Play this with the sound on.\n\nJanet knows the sound of a sleeping city. She also knows how far it is from the couch to the children’s beds in the dark.',
'Leave the soundtrack as it is. The gap after the first question is deliberate. Ask readers what noise they stopped noticing at home.',{link:'Kindle',tiktok:'Turn your sound on. You’re about to hear the exact moment two thousand people underground are in trouble.',tags:'#SciFiThriller #Bookstagram #SuspenseBooks'})
add('one-way','meet','Seventeen',19,'Smoke rises over New York. A teenager’s parents put her on a flight off Earth. She asks to stay. The engines ignite as she wonders whether she will turn eighteen in time.',
'Sophie’s parents got her a seat on a ship leaving Earth forever. They think it’s the best thing they’ve ever done for her.\n\nThe boy she grew up with in New York couldn’t get a seat. When Sophie filed a petition to stay behind, she got a therapist.\n\nNow she’s rooting for a launch delay. Her eighteenth birthday is coming.',
'Her parents are counting down to launch. Sophie is counting down to her eighteenth birthday.\n\nShe needs one launch delay.',
'Lead with Sophie’s voice. Save the detail about the boy in New York for a reply if someone asks why she wants to stay.',{link:'Kindle',tiktok:'Your parents sign you up to leave Earth forever. You ask to stay. They get you a therapist. Your birthday wish? A launch delay.',tags:'#Bookstagram #DystopianBooks #SciFiBooks'})
add('underground','sample','Under the desert',underground,null,
'If you drive across this part of New Mexico in 2126, you might miss a city of two thousand people. The first clues are the growing domes.\n\nFollow the stairs all the way down. The people in charge of keeping everyone alive start their day here.',
'Swipe down a hundred steps beneath the New Mexico desert. The crops are upstairs. The city’s heartbeat is at the bottom.',
'Give readers who like the closed world of Wool a concrete reason to try this one.',{link:'Kindle',tags:'#Worldbuilding #ScienceFiction'})
add('engineer','sample','The engineer','Sparrow-Engineer.jpg','Dan English seated beside a lamp and books. The question reads “How do you keep a city breathing underground?”',
'When a city is underground, who gets the lowest floor?\n\nIn Sparrow, it goes to the equipment. Air, water, power. Up on the surface, the desert looks almost empty.\n\nI spent my career in electrical engineering. If you could inspect one part of this city, where would you start?',
'A hundred steps below the desert, the machines have a floor of their own.\n\nI’m Dan English, an electrical engineer. Ask me about the city under New Mexico.',
'Use Dan’s own photo. Pick a real reader question for a short follow-up in his own words.',{tags:'#MeetTheAuthor #ScienceFiction'})
add('review','sample','The starred review','Sparrow-Review.jpg','A flooded Manhattan beneath the BlueInk starred review. “The ever-increasing tension and intrigue are exceptional.” Sparrow by Dan English.',
'BlueInk gave Sparrow a starred review. The part of the review I’d point you to is about David Webb. It takes a whole city to get a ship off Earth, and all he needs is for one person to come home.',
'The countdown is the same for everyone in Sparrow. For David Webb, every hour is another chance for Janet to come home.\n\nA starred review from BlueInk.',
'Use the complete attributed line on the artwork. The link goes to the book. The review is available under Strategy.',{link:'Kindle'})
add('read','sample','Get the book','Sparrow-Read.jpg','The paperback cover of Sparrow by Dan English against the Milky Way. “Would you leave Earth without her?”',
'Janet went to look after her sick brother. David stayed behind with the children. Now the ship is nearly ready to leave Earth, and Janet still hasn’t made it back.\n\nIf you like a long science fiction novel told from several points of view, start here.',
'Two thousand people are getting ready to leave Earth. David Webb is waiting for one person to come home.\n\nA science fiction novel in six voices, and the first book in the ColonyX series.',
'Pin this where a curious visitor will find it. The paperback listing also lets readers switch formats.',{link:'Paperback',buy:true})
add('keepsake','share','One small thing',keepsake,null,
'Try this before your next book club vote. You have one minute to pick something that would fit in a pocket. It’s the last thing you’ll take from Earth.\n\nWrite it down. Now guess what the person next to you chose. Read the answers aloud. Keep them until you’ve finished the book.',
'If Earth had to fit in your pocket, what would you take?\n\nPick yours before you swipe. Save the answers for the night your book club finishes Sparrow.',
'Give a club host a ready opening activity. The discussion guide has eight more questions.',{tags:'#BookClub #BookClubQuestions'})
add('clover','share','The clover','Sparrow-Clover.jpg','A small clover in a growing dome. “What would you grow just because you missed it?” Sparrow by Dan English.',
'Renee has two thousand people to feed. She grows beans, kale and tomatoes. And then there’s the little pot of clover.\n\nIf you had room for just one plant from home, what would it be? I’d love to know where it grew.',
'A greenhouse can keep you fed. A pot of something from home might do something else entirely.\n\nWhich plant would you want on your windowsill?',
'Invite specific memories. Reply in your own words and ask before sharing anyone’s story.')
add('photos','share','A last look at Earth',{slides:photos,archive:'Sparrow-Carousel.zip'},null,
'Five images from the Sparrow trailer, starting above the flooded streets of Manhattan in 2126.\n\nIf you could take a single photograph before leaving Earth, where would you stand? Which way would you face?',
'You can take one last photo of Earth. Which place would you want to remember exactly as it was?',
'Let people supply the sixth photograph in words. The five stills tell a short story in order.')
add('orbit','share','Beyond Earth',{slides:orbit,archive:'Sparrow-Orbit.zip'},null,
'Imagine looking down through that round window on your last night near Earth. Somewhere in those lights is a street you know by heart.\n\nWhat would you look for first?',
'On the last night near Earth, the lights are still on. Four widescreen stills from the Sparrow trailer, starting at the window of the Eagle.',
'Use one full-width still in a reader letter, or all four on Facebook. Check the crop on a phone.')
add('poll','story','The vote','Sparrow-Poll.jpg','Domes at sunset. “The ship is leaving. Your wife isn’t back. Do you take the kids?” Sparrow by Dan English.',
'What would make you change your mind?','Take them / Wait for her',
'Add a poll sticker below the title. Use the two options on either side of the slash. Ask the follow-up when you share the result.')
add('sample','story','The sample link','Sparrow-Sample.jpg','The book cover floats above Earth with the words “Read the opening pages.”',
'Yesterday’s question was David’s. Here’s where his story begins.','Read a sample',
'Place a link sticker below the cover and label it with the text below. Paste the Kindle or Apple Books link into the sticker.')
export const weeks=[
 ['Start with one family.','Save the first film’s results. After the poll, note the reasons readers give for waiting or boarding.',['four-names','underground','read']],
 ['Test the threat from within.','Compare the two opening films on the same channel. Reply to a real engineering question.',['inside-job','engineer','clover']],
 ['Give readers a reason to try it.','Which prompts lead to store visits? Offer a book club host the pocket game and reading guide.',['silence','review','keepsake']],
 ['Help one reader bring another.','Follow up with an interested host. Look for store orders after the reporting window closes.',['one-way','photos','orbit']]
]
