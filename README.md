# VoiceIt microphone recorder update

This update replaces file selection with direct browser microphone recording. The browser records with MediaRecorder and sends the recording to `/v1/transform` after the user presses Transform.

## Deploy
Replace the files in your GitHub repository root with these files, commit, and redeploy the Render service.

## Notes
- The site must use HTTPS (Render provides this).
- The browser asks permission for microphone access.
- This records first, then transforms after Stop; it is not real-time live voice changing.
- Audio effects are not AI voice cloning or exact cartoon-character imitation.
