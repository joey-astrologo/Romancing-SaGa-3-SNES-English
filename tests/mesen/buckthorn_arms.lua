-- The cave's Punch row uses a length from the FD:9800 directory. Ordinary
-- assisted peony/narcissus requests leave the fixed-width mode enabled.
local directory=assert(os.getenv("RS_OUT")).."/"
local restore=directory:find("/restore/")~=nil
local function prepare()
    local ram=emu.memType.snesWorkRam
    emu.write(0x965,2,ram)
    emu.write(0x91e,0x10,ram)
end
emu.addMemoryCallback(prepare,emu.callbackType.exec,restore and 0x5e6963 or 0xc2380f,
    restore and 0x5e6963 or 0xc2380f,emu.cpuType.snes,emu.memType.snesMemory)
local parent=assert(os.getenv('RS_OPENING')):match('^(.*/)')
dofile(parent..(restore and 'narcissus.lua' or 'peony.lua'))
