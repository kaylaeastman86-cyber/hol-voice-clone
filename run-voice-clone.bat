@echo off
echo Running voice clone script...
cd /d "C:\Users\kayla\OneDrive\Claude Folder For Agent\voice-samples"
python voice-clone-notc.py >> voice-clone-cmd-log.txt 2>&1
echo Exit code: %ERRORLEVEL% >> voice-clone-cmd-log.txt
echo Script finished with exit code: %ERRORLEVEL%
pause
