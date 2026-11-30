#!/bin/bash

SCREEN="DSI-1"
TOUCH="pointer:Goodix Capacitive TouchScreen"
export DISPLAY=:0
export XAUTHORITY=/home/medion/.Xauthority

monitor-sensor | while read -r line; do
    case "$line" in
        *"orientation changed: left-up"*)
            xrandr --output "$SCREEN" --rotate normal
            xinput set-prop "$TOUCH" "Coordinate Transformation Matrix" 0 -1 1 -1 0 1 0 0 1
            ;;
        *"orientation changed: normal"*)
            xrandr --output "$SCREEN" --rotate left
            xinput set-prop "$TOUCH" "Coordinate Transformation Matrix" 1 0 0 0 -1 1 0 0 1
            ;;
        *"orientation changed: bottom-up"*)
            xrandr --output "$SCREEN" --rotate right
            xinput set-prop "$TOUCH" "Coordinate Transformation Matrix" -1 0 1 0 1 0 0 0 1
            ;;
        *"orientation changed: right-up"*)
            xrandr --output "$SCREEN" --rotate inverted
            xinput set-prop "$TOUCH" "Coordinate Transformation Matrix" 0 1 0 1 0 0 0 0 1
            ;;
    esac
done
