#!/bin/bash
# Medion Lifetab P8912 Audio Initialization Script

# ALSA mixer unmuting and volume maxing
amixer -c 1 sset 'Speaker' 100% unmute 2>/dev/null || true
amixer -c 1 sset 'Speaker Output' unmute 2>/dev/null || true
amixer -c 1 sset 'Speaker L' unmute 2>/dev/null || true
amixer -c 1 sset 'Speaker R' unmute 2>/dev/null || true
amixer -c 1 sset 'Headphone' 100% unmute 2>/dev/null || true
amixer -c 1 sset 'Headphone Output' unmute 2>/dev/null || true
amixer -c 1 sset 'HP L' unmute 2>/dev/null || true
amixer -c 1 sset 'HP R' unmute 2>/dev/null || true
amixer -c 1 sset 'HPO MIX DAC1' unmute 2>/dev/null || true
amixer -c 1 sset 'Line Out' unmute 2>/dev/null || true
amixer -c 1 sset 'OUT' 100% unmute 2>/dev/null || true
amixer -c 1 sset 'LOUT MIX DAC L1' unmute 2>/dev/null || true
amixer -c 1 sset 'LOUT MIX DAC R1' unmute 2>/dev/null || true
amixer -c 1 sset 'DAC1' 100% 2>/dev/null || true
amixer -c 1 sset 'Class D SPK Ratio Control' '2.77x' 2>/dev/null || true

# PulseAudio defaults for medion user
if [ -d /run/user/1000/pulse ]; then
    su - medion -c "PULSE_SERVER=unix:/run/user/1000/pulse/native pactl set-default-sink alsa_output.platform-bytcr_rt5640.HiFi__Speaker__sink" 2>/dev/null || true
    su - medion -c "PULSE_SERVER=unix:/run/user/1000/pulse/native pactl set-sink-volume alsa_output.platform-bytcr_rt5640.HiFi__Speaker__sink 100%" 2>/dev/null || true
    su - medion -c "PULSE_SERVER=unix:/run/user/1000/pulse/native pactl set-sink-mute alsa_output.platform-bytcr_rt5640.HiFi__Speaker__sink 0" 2>/dev/null || true
fi

alsactl store 1 2>/dev/null || true
echo "SOUND_CONFIGURED_OK"
