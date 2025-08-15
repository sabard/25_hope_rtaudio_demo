FD="$(dirname "$0")"
LICORICE_WORKING_PATH=$FD LICORICE_TEMPLATE_PATH="$FD/drivers" licorice go synth.yaml -y  "$@"
