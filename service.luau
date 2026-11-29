--!nonstrict
-- Deliver changed daemon snapshots even when the optional lyrics bar icon is absent.
local statePath = noctalia.expandPath("~/.cache/noctalia/lyrics/current.json")
local lastSnapshot = nil

function update()
  noctalia.setUpdateInterval(250)
  local snapshot = noctalia.readFile(statePath) or ""
  if snapshot ~= lastSnapshot then
    lastSnapshot = snapshot
    noctalia.state.set("lyricsSnapshot", snapshot)
  end
end
