#!/usr/bin/with-contenv bashio
set +u
CONFIG_PATH=/data/options.json

EUFY_WS_PORT=$(jq --raw-output ".eufy_security_ws_port" $CONFIG_PATH)
DEVICE_SERIAL=$(jq --raw-output '.device_serial // ""' $CONFIG_PATH)
PREWARM=$(jq --raw-output '.prewarm // true' $CONFIG_PATH)
PREWARM_TIMEOUT_SECONDS=$(jq --raw-output '.prewarm_timeout_seconds // 8' $CONFIG_PATH)
PREWARM_ENTITY=$(jq --raw-output '.prewarm_entity // ""' $CONFIG_PATH)

echo "Starting EufyP2PStream. eufy_security_ws_port is $EUFY_WS_PORT"
python3 -u /eufyp2pstream.py "$EUFY_WS_PORT" "$DEVICE_SERIAL" "$PREWARM" "$PREWARM_TIMEOUT_SECONDS" "$PREWARM_ENTITY"
echo "Exited with code $?"
