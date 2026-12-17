# Shared SDK paths and cache keys for the two M64Plus FZ cartridges.
sdk="$mr64_repo/build/n64/fz-sdk"
patch="$mr64_repo/scripts/n64/fz/libdragon-fz.patch"
rev=$(python3 -c 'import json;print(json.load(open("third_party/deps.lock.json"))["libdragon"]["revision"])')
t3d_rev=$(python3 -c 'import json;print(json.load(open("third_party/deps.lock.json"))["tiny3d"]["revision"])')
# The stamp names both the libdragon revision and the patch contents, so an
# updated patch rebuilds the SDK. "pm1": built with checkout-independent paths.
stamp="$sdk/stamp-$rev-$(shasum -a 256 "$patch" | cut -c1-12)-pm1"
t3d_patch="$mr64_repo/scripts/n64/fz/tiny3d-fz.patch"
t3d_key="$stamp-$t3d_rev-$(shasum -a 256 "$t3d_patch" | cut -c1-12)"
t3d_stamp="$sdk/tiny3d/build/mr64-fz.stamp"
