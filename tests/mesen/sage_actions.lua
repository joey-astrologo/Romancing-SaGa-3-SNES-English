-- Reuse Thyme's Defend fixture, with the third panel set to these Julian
-- slots and negative checks. No battle record is changed in actual play.
local src=assert(os.getenv("RS_OPENING")):gsub("opening%.lua$","thyme_actions.lua")
local f=assert(io.open(src,"rb"))
local script=f:read("*all")
f:close()
local text,n=script:gsub("local cases={.-\n}",[[
local cases={
    slice="{{0x34cc,0x15a6},{0x3260,0x1597},{0x2874,0x153d}}",
    head="{{0x34cc,0x15a6},{0x3260,0x1597},{0x29fa,0x155b}}",
    old="{{0x34cc,0x15a6},{0x3260,0x1597},{0x2874,0x155b}}",
    reject="{{0x34cc,0x15a6},{0x3260,0x1597},{0x2874,0x154c}}",
    spare="{{0x34cc,0x15a6},{0x3260,0x1597},{0x29fa,0x153d}}",
}]])
assert(n==1)
assert(load(text))()
