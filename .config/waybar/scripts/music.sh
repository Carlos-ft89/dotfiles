#!/bin/bash

playerctl_metadata() {
  playerctl metadata --format "{{artist}} - {{title}}" 2>/dev/null || echo ""
}

playerctl_status() {
  playerctl status 2>/dev/null || echo "Stopped"
}

status=$(playerctl_status)

if [[ "$status" == "Playing" ]]; then
  text=$(playerctl_metadata)
  tooltip="Now Playing: $text"
  class="playing"
  alt="playing"
elif [[ "$status" == "Paused" ]]; then
  text=$(playerctl_metadata)
  tooltip="Paused: $text"
  class="paused"
  alt="paused"
else
  text=""
  tooltip="No player active"
  class="stopped"
  alt="stopped"
fi

echo "{\"text\":\"$text\",\"tooltip\":\"$tooltip\",\"class\":\"$class\",\"alt\":\"$alt\"}"
