WADAN   /   Windows personal music studio

Extract the entire ZIP and open Install.cmd. This copies the website and starter
files into the wadan folder on your Windows Desktop. You can instead copy the
extracted wadan folder to your Desktop yourself. No administrator access needed.

Open Wadan.html with Chrome or Edge. Click Connect folder, select Desktop/wadan
and grant read/write access. Use the same folder when asked again. Only grant
access to this dedicated folder. If your Desktop syncs with OneDrive, this folder
may also sync. The app works without a web server or a login.

Songs holds MP3 and WAV files. Projects holds JSON snapshots with your lyrics,
settings and original Wadan baseline. New files get distinct names. No existing
song or project is intentionally replaced. You can copy files into either folder
and click Refresh. Keep a backup of your folder.

WADAN LIVE (sing new lyrics from this website): open Colab\Wadan-Live.ipynb in Google
Colab (T4 GPU) and click Run all. After about 10 minutes it shows a private link: copy it.
In Studio open "Sing with Wadan Live", paste the link and click Connect. Then write
lyrics and click Sing now, or click Sing now on any library song. The song comes back
in the trained Wadan voice and is saved in Songs (and in Google Drive). A full 4-5
minute song takes about 3-5 minutes. The link stops working when the Colab session ends;
start it again for a new link. Every song in the list also has a Share button.

WADAN LIBRARY: Projects also holds 12 full-length original songs (Library 01 to
Library 12), 4 to 5 minutes each, in all five styles. To sing them, open
Colab\Wadan-Library-Maker.ipynb in Google Colab (T4 GPU), run cells 1 and 2, then
cell 4 to download a zip. Unzip it into the Songs folder and click Refresh: each song
appears under Wadan library. After training the voice with Wadan-Voice-Trainer, cell 3
adds a "Title - Wadan voice" version of every song. Cell 5 sings your own lyrics as a
full song. Nothing is installed on this PC.

TEST SONGS: Projects holds 13 original test songs (Test 01 to Test 13) in different
styles, tempos and scripts. Under Songs, each one shows Copy for Colab. Generate it
in Colab, save the MP3 with the song's title (add " - Take 2" and so on for more
takes) and import it: the takes appear under that test. Rate every take with stars;
ratings are kept in wadan/ratings.json. Tests 12 and 13 are the baseline song typed
in Roman Urdu and Urdu script, to compare with the original.

Hindi and Urdu lyrics typed in Urdu script or Roman letters are sent to the singer
as Devanagari automatically. Pashto is switched off for now.

For old songs, import audio files or a saved Colab .ipynb with embedded audio.
In Colab use File > Download > Download .ipynb without clearing the outputs.
This importer only reads output data. It does not run the notebook. If audio
was not embedded, download the tracks individually or extract your song ZIP and
import the audio files. The included 60-second starter is instrumental only.

To sing new lyrics, open Studio, enter your song, then copy the project.
Open the linked Wadan Colab studio, run setup cells 1 and 2 and the live form
on a connected T4, paste in the project field, click Load project and Generate
Song. Bring the downloaded MP3 or WAV into Songs. Colab availability varies.

Optional direct generation is for users already running a compatible ACE-Step
1.5 REST server on http://127.0.0.1:8001 with browser access enabled.
It is not included. No cloud key is required by this app. Do not disable
browser security if a request is blocked. Use the Colab workflow instead.
The editor sends song text only when you request a render or paste it into
Colab. Saving, importing, browsing and playback are local.
