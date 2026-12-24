import fs from 'node:fs'
const load=f=>JSON.parse(fs.readFileSync(new URL(f,import.meta.url)))
const {photos,orbit}=load('./albums.json')
const {underground,keepsake}=load('../slides/posts.json')
export const store={Kindle:'https://www.amazon.com/dp/B0HTK7MTTF',Paperback:'https://www.amazon.com/dp/B0HP8L5YHB','Apple Books':'https://books.apple.com/us/book/sparrow/id6847891972'}
export const groups=[
 ['meet','Catch a reader’s attention','Open with one choice. Each short film gives someone a different reason to try the book.'],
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
add('four-names','meet','Four names',16,'Four names are scratched on a stone. A train passes, rockets wait and a window looks down on Earth. Will David leave without Janet?',
'Eric scratches four names into a rock in the New Mexico desert. His father is right there. So is his sister. His mother is hundreds of miles away.\n\nIf Janet misses the flight off Earth, should David take their children without her?',
'There are four names on the rock. Only three members of the family are standing beside it.\n\nHow long would you wait for the fourth?',
'Start here. Test the family story first. Use the same store and placement for Inside job.',{link:'Kindle',tiktok:'He included his mother’s name. She might never see it. Would you take the kids without her? Find the free sample on Kindle.'})
add('inside-job','meet','Inside job',16,'Yellow buses race toward a dust storm. An explosion follows. The next shipment is water. Who knew the route?',
'The ambush was too well timed. Someone knew exactly where to wait for the convoy.\n\nIn two days, another one has to leave Las Cruces. This time it’s carrying the water. Would you send it?',
'Someone knew the route. Someone knew the hour. The next shipment is water.\n\nWhat do you change first?',
'Compare with Four names on the same weekday. This time the danger comes from inside the mission.',{link:'Kindle',tiktok:'A city of 2,000 people needs water. Someone just gave away the last convoy’s route. Would you risk another one? Try the Kindle sample.'})
add('silence','meet','The silence',12,'A blue reactor and underground corridor give way to a sudden loss of power in the settlement.',
'Try it tonight. Listen for the machine in your house that runs so often you forget it’s there. A refrigerator. A fan. The furnace.\n\nNow imagine that sound is the only way you know a city of two thousand people can still breathe.',
'Three years underground. You can sleep through the sound of the vents.\n\nWhat wakes you up is the silence.',
'Follow the tour with the sound of a system failing. The text works even with the sound off.',{link:'Kindle',tiktok:'In an underground city, the sound that wakes you up is silence. A science fiction thriller. Read a sample on Kindle.'})
add('one-way','meet','One way',15,'An evacuation crosses the desert. A rocket launches as the question “Would you go?” appears.',
'Suppose your name made the passenger list. Someone you love says they’re staying.\n\nYou have until tomorrow to decide. What would you need to hear from them before you could leave?',
'You get a seat on a one-way flight off Earth. The person you love wants to stay.\n\nWhat would you say to each other tonight?',
'Use this as a hypothetical question. Let the replies suggest the next topic.',{tiktok:'Your seat is confirmed. The person you love says they’re staying. Would you still go?'})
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
