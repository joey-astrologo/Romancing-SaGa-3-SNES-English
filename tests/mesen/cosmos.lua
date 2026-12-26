-- All bank numbers at both ends of the allocation, then every cursor in 75.
local out=assert(io.open(os.getenv('RS_OUT')..'/routes.bin','wb'))
local trace=assert(io.open(os.getenv('RS_OUT')..'/edges.tsv','w'))
local function hook(pc,fn)
    emu.addMemoryCallback(fn,emu.callbackType.exec,pc,pc,emu.cpuType.snes,emu.memType.snesMemory)
end
local function write(addr,val)
    emu.write(addr,val%256,emu.memType.snesWorkRam)
end
local edges={0,0x0001,0x3c80,0x7fff,0x8000,0x9828,0xfffe,0xffff}
local modes={0,15,16,256}
local n,started,entered=0,nil,false
local main=256*#edges*#modes
local count=main+114*#modes
local bank,at,mode
hook(0xc01c20,function()
    assert(not started)
    if n==count+65536 then
        out:close()
        trace:close()
        emu.stop(0)
        return
    end
    if n<main then
        bank=n//(#edges*#modes)
        at=edges[(n//#modes)%#edges+1]
        mode=modes[n%#modes+1]
    elseif n<count then
        bank,at,mode=0xef,0x892c+(n-main)//#modes,modes[n%#modes+1]
    else
        bank,at,mode=0x75,n-count,0
    end
    local cursor=(at+1)%65536
    write(0x78,cursor)
    write(0x79,cursor//256)
    write(0x7a,bank)
    write(0x8d,mode)
    write(0x8e,mode//256)
    entered=false
    started=emu.getState().masterClock
end)
hook(0x746ea4,function()
    assert(bank==0x75 and not entered)
    entered=true
end)
local function finish(hit)
    assert(started)
    local s=emu.getState()
    assert(s['cpu.sp']==0x1fff and s['cpu.x']==0xa55a and s['cpu.y']==0x5aa5)
    assert((s['cpu.ps']&0x30)==(hit and 0 or 0x20))
    if n<count then
        trace:write(string.format('%02X %04X %d %d %d %d\n',bank,at,mode,hit and 1 or 0,
                                  entered and 1 or 0,s.masterClock-started))
    end
    out:write(hit and '1' or '0')
    n=n+1
    started=nil
end
hook(0xfa5c1c,function()finish(true)end)
hook(0xfa5b10,function()finish(false)end)
