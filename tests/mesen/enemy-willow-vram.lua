-- Use the same window definitions for standalone and integrated replays.
return dofile(assert(os.getenv("RS_TEST")).."/willow-windup.lua")
