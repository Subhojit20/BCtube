# AutoTube Scene Builder

The builder prepares a reviewable visual plan before a video is rendered. It
uses scene-specific Wikimedia Commons images or supplied images, with camera
keyframes evaluated on each output frame. It does not invent an animated
character performance from a still image.

## Activate

In PowerShell run

    Set-Location D:\AutoTube\short_automation
    & "D:\DockerDesktop\resources\bin\docker.exe" compose up -d --build remotion
    & "D:\DockerDesktop\resources\bin\docker.exe" compose restart python

Import both workflows into n8n as new workflows

- `workflows/autotube-scene-builder.json`
- `workflows/autotube-render-scene-plan.json`

Existing workflows remain available.

## Build and inspect

In **AutoTube Scene Builder → Set Reference**, set `referenceUrl` to a public
YouTube video link. URL-only mode uses its title as a topic starting point.
For fuller analysis, supply a transcript or a permitted local clip by placing
it in `assets/story` and entering its filename in `referenceFile`.
`topicHint` can specify the subject. Keep other reference fields empty.

Local clips are analyzed at 30 fps for brightness and frame-to-frame motion.
With `visualAnalysis` enabled, the local vision model also describes nine
sampled frames. This is a sample of visual content, not a semantic analysis
of every frame. Install the model first if desired

    & "D:\DockerDesktop\resources\bin\docker.exe" compose exec ollama ollama pull qwen2.5vl:3b

The same model can check candidate images when `verifyImages` is enabled.
Without it, image selection relies on search metadata and requires review.
You can instead set `sceneImages` to comma-separated filenames in
`assets/story`, one per generated scene in order. Supply images you may use.
The scene count is shown in the analysis output.

Execute the manual trigger. **Build Scene Plan** stops before rendering and
returns a `planId` and `previewPath`. Open the corresponding Windows folder
`D:\AutoTube\short_automation\videos\scene_plans\<planId>\`. Inspect
`preview.jpg` and `plan.json` for the images, narration, visual directions,
camera keyframes and credits. The preview shows three camera positions per scene.

Commons searches use public-domain, CC0 or CC BY metadata. Review the original
file pages and license terms. Credits are stored in the plan and added to the
video description in the storyboard JSON. Copy the applicable credits into
your YouTube description when publishing.

## Render an approved plan

Open **AutoTube Render Scene Plan**, enter the reviewed `planId` in **Set Plan
ID**, and execute the manual trigger. The resulting MP4 is saved in `videos`.
To revise the plan, rerun the builder with a clearer topic or supply your own
images. Check factual accuracy and narration before publishing.

## Troubleshooting

The builder stops if it cannot find a suitably licensed image. Check internet
access for the Python container, use a more specific topic, or supply images.
The optional vision model may be slow on CPU. If it is not installed, leave
`visualAnalysis` and `verifyImages` off.
