-- Scene flag check for tools/debug/regen.py: logs SCENE_OK / SCENE_FAIL whenever RAM byte SCENE_FLAG == SCENE_VAL
-- flips. The warp itself is the edited save (tools/debug/save.py).
local last
L.on_frame(function(n)
  local ok = memory.readbyte(SCENE_FLAG) == SCENE_VAL
  if ok ~= last then
    L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. "frame " .. n)
    last = ok
  end
end)
