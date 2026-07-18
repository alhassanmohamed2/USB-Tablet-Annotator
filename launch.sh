#!/bin/bash

# Directory where the script is located (resolves symlinks)
SOURCE=${BASH_SOURCE[0]}
while [ -L "$SOURCE" ]; do # resolve $SOURCE until the file is no longer a symlink
  DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )
  SOURCE=$(readlink "$SOURCE")
  [[ $SOURCE != /* ]] && SOURCE=$DIR/$SOURCE # if $SOURCE was a relative symlink, we need to resolve it relative to the path where the symlink file was located
done
PROJECT_DIR=$( cd -P "$( dirname "$SOURCE" )" >/dev/null 2>&1 && pwd )

cd "$PROJECT_DIR"

# 1. Cleanup old processes
pkill -f "python.*server.py"

# 2. Start ADB (Log to file, don't show output)
./start_usb.sh > /tmp/usb_tablet_annotator_usb.log 2>&1

# 3. Start Server
# Smart Mode:
# 1. If 'venv' exists locally, use it.
# 2. If no 'venv', use system 'python3'.

PYTHON_CMD="python3"
if [ -f "$PROJECT_DIR/venv/bin/python" ]; then
    PYTHON_CMD="$PROJECT_DIR/venv/bin/python"
fi

$PYTHON_CMD server.py
