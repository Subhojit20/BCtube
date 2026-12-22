# AutoTube Reference Story Studio

This workflow analyzes a supplied reference, researches the topic independently,
drafts a new storyboard, scores the hook and renders a new video using Story Studio.
It does not reuse the reference footage, audio, music or captions in the output.

## Start

From Windows PowerShell:

    Set-Location D:\AutoTube\short_automation
    & "D:\DockerDesktop\resources\bin\docker.exe" compose restart python

Import `workflows/autotube-reference-story.json` into n8n at http://localhost:5678
as a new workflow. The existing workflows remain available.

## Supply a reference

In **Set Reference**, use either:

- `referenceFile` — a local video you have permission to use, copied to
  `D:\AutoTube\short_automation\assets\story\`. Enter only the filename,
  for example `reference.mp4`. English speech is transcribed with the existing
  local Whisper model. Clips must be at most 180 seconds and 150 MB.
- `transcript` or `referenceNotes` — paste text describing the clip.

`referenceUrl` accepts a public YouTube video or Shorts link. With no file,
transcript or notes, the workflow retrieves the public video title through
YouTube's oEmbed service and uses it as a topic starting point. It cannot
analyze the clip's narration or visuals from the URL alone. Paste a transcript
or notes, or supply a permitted local clip, for a closer analysis.
`topicHint` can narrow the independent Wikipedia search. Set `category` and
`visualStyle` as desired.

The analyzer estimates cuts from the clip. Optional `visualAnalysis` samples
four frames with a local vision model. This requires `qwen2.5vl:3b` in Ollama.
To install it, run

    & "D:\DockerDesktop\resources\bin\docker.exe" compose exec ollama ollama pull qwen2.5vl:3b

Then enable `visualAnalysis`. This download uses disk space and rendering time.
The model name can be changed with the Python service environment variable
`AUTOTUBE_VISION_MODEL`. Frame sampling cannot inspect every scene.

## Run and review

Execute the manual trigger. The workflow creates the storyboard and renders
one MP4. The **Analyze Reference** output contains the analysis, sources, hook
score and report path. The report JSON and generated video are in `videos/`.
The video response includes the MP4 path and the existing Story Studio review.

The score is an editorial estimate. Review the sources, factual claims,
originality, visuals and audio before publishing. A wording overlap check is
included, but it cannot determine copyright clearance or monetization eligibility.
No video is uploaded automatically.

## Troubleshooting

If the endpoint returns 404, restart the Python service. If search fails,
check the service's internet access and try a more specific `topicHint`.
If the optional vision model is unavailable, disable `visualAnalysis` or
install it. Check logs with

    & "D:\DockerDesktop\resources\bin\docker.exe" compose logs --tail 100 python
