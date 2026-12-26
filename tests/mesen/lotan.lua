-- Compare the three possible exits throughout the kitchen and meeting reader.
local out=assert(io.open(os.getenv('RS_OUT')..'/clocks.tsv','w'))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,val)
    emu.write(addr,val%256,emu.memType.snesWorkRam)
end
local modes={0,15,16,256}
local n,started,custom=0,nil,false
local size=0x1c02
local bank,at,mode
hook(0xc01c20,function()
    assert(not started)
    if n==2*size*#modes then
        out:close()
        emu.stop(0)
        return
    end
    bank=0x53+2*(n//(size*#modes))
    at=0x7fff+(n//#modes)%size
    mode=modes[n%#modes+1]
    write(0x78,at+1)
    write(0x79,(at+1)//256)
    write(0x7a,bank)
    write(0x8d,mode)
    write(0x8e,mode//256)
    custom=false
    started=emu.getState().masterClock
end)
hook(0x67a24a,function()
    assert(not custom)
    custom=true
end)
local function finish(hit)
    assert(started)
    local s=emu.getState()
    assert(s['cpu.sp']==0x1fff and s['cpu.x']==0xa55a and s['cpu.y']==0x5aa5)
    assert((s['cpu.ps']&0x30)==(hit and 0 or 0x20))
    assert(hit or not custom)
    out:write(string.format('%02X %04X %d %d %d\n',bank,at,mode,custom and 2 or (hit and 1 or 0),
                            s.masterClock-started))
    n=n+1
    started=nil
end
hook(0xfa5c1c,function()finish(true)end)
hook(0xfa5b10,function()finish(false)end)
