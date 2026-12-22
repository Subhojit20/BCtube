# AutoTube Pro Studio

The original workflow and Python renderer are preserved. The Compose override now
starts the enhanced video API and a Remotion rendering service. The API falls back
to MoviePy if Remotion is unavailable and reports that in its response.

## Start

In Windows PowerShell:

    cd D:\AutoTube\short_automation
    & "D:\DockerDesktop\resources\bin\docker.exe" compose up -d --build python remotion

The first build downloads Python, Node, and Chromium dependencies. The English
speech-timing model and Piper voice are stored locally in models/ and voices/.

## Use in n8n

Import workflows/autotube-pro-studio.json as a new workflow and save it.
Use Set Topic to change the topic and these optional fields:

- renderer: remotion or moviepy. Remotion is the default in this workflow.
- music: true or false. Music is mixed when videos/background.mp3 exists.
- demoFile: leave empty, or enter a filename such as demo.mp4. Put the recording
  in assets/demos/. Screen recordings use MoviePy for that render.
- demoScene: zero-based scene index where the recording should appear.

The renderer creates a code example when a scene mentions Databricks, Spark, or
PySpark. These examples are illustrative. Review them before publishing.
Diagrams use recognized tools mentioned in the topic or script. Other scenes
use a general animated graphic.

Execute the workflow and open the MP4 path returned by Generate Video. Its
renderer and warnings fields report the actual renderer and any fallback.
Timed captions use the local English Whisper model. Estimated captions are
used if speech timing fails. Review captions, audio, and content before publishing.

## Screen recordings

Record a window with OBS Studio and save the recording in assets/demos/.
Set demoFile to its filename in Set Topic. The recording is fitted into the
scene without its original audio. Short clips loop to fill the scene.

## Music

Use a track you have permission to publish. Save it as videos/background.mp3.
Set music to false to omit it. Narration stays at the foreground level.

## Restore the previous renderer

Restore docker-compose.override.yml from docker-compose.override.pre-pro.bak,
then run compose up -d python. The original scripts and workflows remain.
