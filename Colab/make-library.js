// Builds the Wadan song library: full-length songs (4–5 minutes) saved as Projects/Library NN - Title.json.
// Usage: node Colab/make-library.js [--write]   (run from the wadan folder)
// Prompts come from Wadan.html itself, so they match what the studio would send.
const fs = require('fs'), path = require('path')
const root = path.join(__dirname, '..'), write = process.argv.includes('--write')
const html = fs.readFileSync(path.join(root, 'Wadan.html'), 'utf8')
const prm = html.slice(html.indexOf('const songType='), html.indexOf('// What goes to the singer'))
const { buildPrompt } = new Function(prm + '\nreturn {buildPrompt}')()

// Each song: title, style, bpm, seconds, mood, then sections. A chorus is written once and repeated by the builder.
const songs = [
 { title: 'Dil Ki Dehleez', style: 'Hindustani ghazal', bpm: 72, seconds: 300, mood: 'Slow romantic ghazal',
   verse1: `दिल की दहलीज़ पे बैठा हूँ मैं
तेरी आहट का इंतज़ार लिए
शाम ढलती रही चुपके चुपके
आँखों में तेरा दीदार लिए`,
   pre: `कोई तो कह दे हवाओं से
वो मेरा पैग़ाम ले जाएँ`,
   chorus: `आ जा कि दिल की दहलीज़ पे
दीप जलाए बैठा हूँ
तेरी यादों की चादर ओढ़े
रात बिताए बैठा हूँ`,
   verse2: `चाँद ने पूछा तेरा पता
तारों ने तेरी बात कही
मैं ने हर इक साँस में तुझको
अपनी पूरी कायनात कही`,
   bridge: `ग़म भी तेरा, ख़ुशी भी तेरी
ये दिल भी तेरा, ये जाँ भी तेरी
जिस दिन तू लौट के आएगा
वो सुबह होगी मेरी`,
   outro: `दिल की दहलीज़ पे
दीप जलाए बैठा हूँ` },

 { title: 'Rang Rez', style: 'Romantic Sufi pop', bpm: 96, seconds: 270, mood: 'Joyful Sufi love song',
   verse1: `ओ रंगरेज़ा रंग दे मुझको
अपने इश्क़ के रंग में
जैसे सावन रंग देता है
धरती को हर अंग में`,
   pre: `ना लाल ना पीला ना धानी
मुझे चाहिए रंग रूहानी`,
   chorus: `रंग रेज़ा रंग दे, रंग दे
मेरा चोला तेरे नाम का
रंग रेज़ा रंग दे, रंग दे
हर लम्हा तेरे काम का`,
   verse2: `तेरी गलियों की धूल भी मुझको
लगती है जैसे चंदन
तेरे नाम से शुरू होती है
मेरी हर सुबह, हर बंधन`,
   bridge: `मैं ना रहूँ, बस तू ही रहे
ये रंग कभी ना उतरे
जनम जनम तक इश्क़ तेरा
मेरी रूह में बिखरे`,
   outro: `रंग रेज़ा रंग दे
मुझे अपने रंग में रंग दे` },

 { title: 'Pehli Barsaat', style: 'Acoustic romance', bpm: 84, seconds: 270, mood: 'Fresh first-love ballad',
   verse1: `पहली बरसात की पहली बूँद
तेरे गालों पे आके ठहरी
मैं ने देखा तो यूँ लगा
जैसे रुक गई हो दोपहरी`,
   pre: `छतरी भूल के घर पे
हम दोनों भीगते रहे`,
   chorus: `ये पहली बरसात, ये पहली मुलाक़ात
तेरा हाथ मेरे हाथ में
भीगी भीगी सी ये रात
कुछ कहती है तेरी बात में`,
   verse2: `काग़ज़ की कश्ती बहती रही
गलियों के उस पानी में
तेरी हँसी की गूँज रही
मेरी पूरी कहानी में`,
   bridge: `बादल गरजे तो डर के तू
मुझसे लिपट जाती है
मौसम बदले, साल बदलें
ये याद ना जाती है`,
   outro: `ये पहली बरसात
तेरा हाथ मेरे हाथ` },

 { title: 'Rooh Ki Pyaas', style: 'Sufi ballad', bpm: 80, seconds: 300, mood: 'Devotional Sufi ballad',
   verse1: `रूह की प्यास बुझे कैसे
दरिया भी तेरे बिन सूखा है
सजदे में झुका है सर मेरा
दिल तेरे दर का भूखा है`,
   pre: `मौला सुन ले मेरी सदा
मैं तेरा हूँ, बस तेरा`,
   chorus: `अल्लाह हू, अल्लाह हू
हर साँस में बस तू ही तू
रूह की प्यास तू ही बुझाए
मेरे मौला, मेरे रहबर तू`,
   verse2: `दुनिया के मेले में खोया
ढूँढा तुझे हर इक चेहरे में
आख़िर मिला तू अपने अंदर
दिल के ख़ामोश पहरे में`,
   bridge: `ना मंदिर में, ना महलों में
ना सोने चाँदी के गहनों में
तू मिलता है उस आँसू में
जो गिरता है दुआ के लम्हों में`,
   outro: `अल्लाह हू, अल्लाह हू
हर साँस में बस तू ही तू` },

 { title: 'Sheher Ki Raat', style: 'Cinematic pop', bpm: 108, seconds: 255, mood: 'Upbeat night-drive pop',
   verse1: `शहर की रात है रौशन रौशन
सड़कों पे चलती है धड़कन
तू है साथ तो लगता है जैसे
सारा जहाँ है मेरा आँगन`,
   pre: `खिड़की खोल दे, गाना तेज़ कर
आज की रात ना होगी फिर`,
   chorus: `चल चलें दूर कहीं
जहाँ ना हो कोई फ़िक्र
शहर की इस रात में
बस तेरा मेरा ज़िक्र`,
   verse2: `चाय की टपरी, मोड़ पुराना
वहीं पे बनता है अफ़साना
तेरी आँखों की चमक में
खो जाए सारा ज़माना`,
   bridge: `कल का किसको पता है यारा
आज ही जी लें हम दोबारा
हाथ पकड़ ले, डर मत अब तू
मैं हूँ ना तेरा सहारा`,
   outro: `शहर की रात में
बस तेरा मेरा ज़िक्र` },

 { title: 'Wo Gali', style: 'Hindustani ghazal', bpm: 70, seconds: 300, mood: 'Nostalgic, bittersweet ghazal',
   verse1: `वो गली अब भी याद करती है
तेरे क़दमों की उस आहट को
मैं भी जाता हूँ शाम ढले
ढूँढने उस मुस्कुराहट को`,
   pre: `दीवारों पे लिखे थे जो
वो नाम अब धुँधले हैं`,
   chorus: `वो गली, वो शाम, वो तेरा नाम
अब भी दिल में बसता है
तू ना सही, तेरी याद सही
ये दिल अब भी हँसता है`,
   verse2: `खिड़की पे रखा वो गुलदान
अब भी तेरी राह तके
मैं ने कितने मौसम देखे
पर ये आँसू ना रुके`,
   bridge: `कभी जो लौटे उस गली में
तो इक पल रुक जाना
उस पुराने पीपल के नीचे
मेरा नाम पढ़ जाना`,
   outro: `वो गली, वो शाम
अब भी दिल में बसती है` },

 { title: 'Saanwal', style: 'Romantic Sufi pop', bpm: 92, seconds: 270, mood: 'Playful romantic Sufi pop',
   verse1: `साँवल मेरा, साँवल मेरा
नैनों में काजल डाले
जब भी वो मुस्काए यारा
दिल मेरा कौन सँभाले`,
   pre: `बाँसुरी की तान पे
नाचे मेरा मन`,
   chorus: `ओ साँवल, ओ साँवल
तेरी अदाओं पे क़ुर्बान
ओ साँवल, ओ साँवल
तू ही मेरा दीन ईमान`,
   verse2: `मेले में जो तू दिखी थी
भीड़ सारी खो गई
तेरी इक नज़र पड़ी तो
दुनिया मेरी हो गई`,
   bridge: `चाँद से कह दो आज छुपे
मेरा चाँद ज़मीं पे है
सारी दुनिया एक तरफ़
मेरा यार यहीं पे है`,
   outro: `ओ साँवल, ओ साँवल
तू ही मेरा दीन ईमान` },

 { title: 'Khat', style: 'Acoustic romance', bpm: 76, seconds: 285, mood: 'Tender love-letter ballad',
   verse1: `इक ख़त लिखा है तेरे नाम
स्याही में घोली है शाम
हर लफ़्ज़ में धड़कन मेरी
हर सतर में मेरा सलाम`,
   pre: `पढ़ लेना धीरे धीरे
जैसे सुनते हैं गीत`,
   chorus: `ये ख़त नहीं, मेरा दिल है
जो तेरे हाथों में है
पढ़ के इसे जो तू मुस्काए
तो सब कुछ बातों में है`,
   verse2: `फूल की पत्ती रखी है
उस पुरानी किताब से
ख़ुशबू उसकी कहती है
मैं ना जागा ख़्वाब से`,
   bridge: `जवाब ना देना चाहे तू
बस इतना कर देना
खिड़की पे इक दीया रख के
मुझे ख़बर कर देना`,
   outro: `ये ख़त नहीं
मेरा दिल है` },

 { title: 'Dargah', style: 'Sufi ballad', bpm: 84, seconds: 285, mood: 'Qawwali-style Sufi ballad',
   verse1: `दरगाह पे आया हूँ ख़्वाजा
ख़ाली झोली लेकर मैं
तेरी चौखट चूम रहा हूँ
आँसू की बोली लेकर मैं`,
   pre: `ताली बजे, ढोलक बजे
दिल मेरा झूमे`,
   chorus: `ख़्वाजा मेरे, ख़्वाजा मेरे
भर दे मेरी झोली
तेरे दर पे सब एक हैं
अमीर हो या भोली`,
   verse2: `चादर लाया फूलों वाली
धागा बाँधा मन्नत का
तेरे दर पे मिलता है सुकूँ
जैसे झोंका जन्नत का`,
   bridge: `ना कोई ऊँचा, ना कोई नीचा
तेरी महफ़िल में
सब के लिए इक ही दुआ
बसती है तेरे दिल में`,
   outro: `ख़्वाजा मेरे, ख़्वाजा मेरे
भर दे मेरी झोली` },

 { title: 'Aasmaan Tak', style: 'Cinematic pop', bpm: 112, seconds: 240, mood: 'Motivational anthem',
   verse1: `गिर के उठना सीखा है मैं ने
हार से भी कुछ पाया है
अँधेरों से लड़ के देखो
आज सवेरा आया है`,
   pre: `रोक सके तो रोक ले
आज मुझे ये ज़माना`,
   chorus: `आसमाँ तक जाना है
सपनों को सच बनाना है
हर मुश्किल से टकरा के
अपना नाम कमाना है`,
   verse2: `माँ की दुआ है साथ मेरे
बाबा का विश्वास है
थक के बैठूँ कैसे मैं
दिल में जलती आस है`,
   bridge: `धूप हो या बारिश हो
क़दम ना ये रुकेंगे
तूफ़ानों के आगे भी
हम ना कभी झुकेंगे`,
   outro: `आसमाँ तक जाना है
सपनों को सच बनाना है` },

 { title: 'Shaam Dhale', style: 'Hindustani ghazal', bpm: 74, seconds: 300, mood: 'Classic evening ghazal (Wadan baseline sound)',
   verse1: `शाम ढले जब याद तेरी
चुपके से आ जाती है
दिल की सूनी महफ़िल में
इक शमा जल जाती है`,
   pre: `जाम उठाऊँ या आँसू
समझ नहीं आता`,
   chorus: `शाम ढले, शाम ढले
तेरी याद सताए
शाम ढले, शाम ढले
दिल तुझको बुलाए`,
   verse2: `परदेस में बैठा हूँ मैं
गाँव की ख़ुशबू याद आए
माँ के हाथ की रोटी जैसी
तेरी हर इक बात आए`,
   bridge: `लौट के आऊँगा इक दिन
ये वादा है मेरा
तब तक इन तारों में ढूँढ
तू चेहरा मेरा`,
   outro: `शाम ढले, शाम ढले
दिल तुझको बुलाए` },

 { title: 'Tere Bina Ghar', style: 'Acoustic romance', bpm: 68, seconds: 285, mood: 'Sad, soft longing ballad',
   verse1: `तेरे बिना ये घर मेरा
घर सा लगता ही नहीं
दीवारें तो वही हैं पर
कोई हँसता ही नहीं`,
   pre: `तेरा कप अब भी रखा है
उसी पुरानी जगह`,
   chorus: `लौट आ, लौट आ
सूना है ये आँगन
लौट आ, लौट आ
तुझ बिन कैसा जीवन`,
   verse2: `तकिये पे तेरी ख़ुशबू
अब भी बाक़ी है कहीं
मैं ने हर कोना ढूँढा
तू मिली मुझको नहीं`,
   bridge: `माफ़ कर दे जो ग़लती हुई
बस इक बार आ जा
टूटे हुए इस दिल को
फिर से तू सजा जा`,
   outro: `लौट आ, लौट आ
तुझ बिन कैसा जीवन` },
]

// Full song structure for 4–5 minutes, with the chorus repeated three times.
function lyricsOf(s) {
  return [
    '[Intro]', '',
    '[Verse 1]', s.verse1, '',
    '[Pre-Chorus]', s.pre, '',
    '[Chorus]', s.chorus, '',
    '[Instrumental]', '',
    '[Verse 2]', s.verse2, '',
    '[Pre-Chorus]', s.pre, '',
    '[Chorus]', s.chorus, '',
    '[Bridge]', s.bridge, '',
    '[Chorus]', s.chorus, '',
    '[Outro]', s.outro,
  ].join('\n')
}

const out = songs.map((s, i) => {
  const d = { title: s.title, singer: 'Wadan', lang: 'hi', style: s.style, bpm: String(s.bpm), seconds: s.seconds, seed: 7427,
              notes: '', lyrics: lyricsOf(s), library_mood: s.mood }
  d.prompt = buildPrompt(d)
  return d
})
for (const [i, d] of out.entries()) {
  const file = path.join(root, 'Projects', `Library ${String(i + 1).padStart(2, '0')} - ${d.title}.json`)
  if (write) fs.writeFileSync(file, JSON.stringify(d, null, 2) + '\n', 'utf8')
  console.log(path.basename(file), '|', d.style, '|', d.bpm, 'bpm |', d.seconds, 's |', d.lyrics.split('\n').filter(l => l && !l.startsWith('[')).length, 'sung lines')
}
console.log(write ? 'Written.' : 'Dry run. Add --write to save.')
