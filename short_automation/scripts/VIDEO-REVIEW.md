# AutoTube Video Review

Story Studio automatically reviews each completed MP4. The Generate Video node returns a review object with status, score, reportPath, suggestedHook and improvements. The full report is saved beside the video as NAME.review.json.

The score is an editorial estimate out of 100. Hook contributes 30 points, curiosity 15, payoff 20, clarity 10, pacing 10 and file checks 15. The local language model assesses narration and scene plans. FFmpeg checks the actual file for format, audio peak, black sections, still sections and quiet sections. The language model uses Whisper words when available.

The default review does not interpret the visual meaning of frames or guarantee future views. A score can be null when the model or media checks fail. The video is retained. Inspect the review status and errors.

## Optional visual feedback

To inspect sampled frames, install a compatible vision model in your existing Ollama instance and set AUTOTUBE_REVIEW_VISION_MODEL in the python service environment in docker-compose.override.yml. For example, use an installed qwen2.5vl:7b model. Restart python after changing its environment. Vision feedback is separate from the numeric score and samples four frames, including the opening.

AUTOTUBE_REVIEW_MODEL overrides the default llama3.1:8b editorial model. AUTOTUBE_OLLAMA_URL overrides the default http://ollama:11434 address.

## Review an existing file

From a client on the Docker network, POST {"videoPath":"NAME.mp4"} to http://python:5001/review-video. The file must be in /videos. If a matching NAME.json storyboard exists it is used. Otherwise the tool transcribes the audio with the local Whisper model.
