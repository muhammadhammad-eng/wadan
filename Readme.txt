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
