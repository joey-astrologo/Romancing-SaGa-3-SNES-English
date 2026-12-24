-- Reuse the previous Thomas checkpoints and row probes for the wider strips.
local source=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","yew_magic.lua")
dofile(source)
