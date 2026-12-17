import AppKit
import CoreMIDI
import AVFoundation
import CoreAudio

let name = "Thimorrow Sounddeck"
let engine = AVAudioEngine()
let keys = AVAudioUnitSampler()
let chimes = AVAudioUnitSampler()
var playing = Set<Int>()
var audioOn = true
var client = MIDIClientRef()
var port = MIDIPortRef()
var sources = Set<MIDIEndpointRef>()
var item: NSStatusItem!
let status = NSMenuItem(title: "Warte auf Sounddeck", action: nil, keyEquivalent: "")
var audioError = false

func panic(_ channel: Int? = nil) {
    for id in Array(playing) where channel == nil || channel == id/128 {
        (id < 128 ? keys : chimes).stopNote(UInt8(id%128), onChannel: 0)
        playing.remove(id)
    }
}

func configureAudio() throws {
    let bank = URL(fileURLWithPath:"/System/Library/Components/CoreAudio.component/Contents/Resources/gs_instruments.dls")
    for (instrument,program) in [(keys,UInt8(0)),(chimes,UInt8(10))] {
        engine.attach(instrument)
        engine.connect(instrument, to:engine.mainMixerNode, format:nil)
        try instrument.loadSoundBankInstrument(at:bank,program:program,bankMSB:121,bankLSB:0)
    }
    engine.mainMixerNode.outputVolume = 0.45
}

func toggleMic() -> String {
    var input = AudioDeviceID(0), size: UInt32 = 4
    var selector = AudioObjectPropertyAddress(mSelector:kAudioHardwarePropertyDefaultInputDevice,
        mScope:kAudioObjectPropertyScopeGlobal,mElement:kAudioObjectPropertyElementMain)
    let unavailable = "Mikrofon unterstützt Mute nicht"
    guard AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject),&selector,0,nil,&size,&input)==0 else {return unavailable}
    var prop = AudioObjectPropertyAddress(mSelector:kAudioDevicePropertyMute,
        mScope:kAudioDevicePropertyScopeInput,mElement:kAudioObjectPropertyElementMain)
    var value:UInt32=0
    guard AudioObjectGetPropertyData(input,&prop,0,nil,&size,&value)==0 else {return unavailable}
    value = value==0 ? 1:0
    guard AudioObjectSetPropertyData(input,&prop,0,nil,size,&value)==0 else {return unavailable}
    return value==1 ? "Mikrofon stumm" : "Mikrofon aktiv"
}

func command(_ code:UInt8) {
    if code == 0 {status.title=toggleMic();return}
    let choices = code==1 ? ["Slack"] : ["T3 Code (Nightly)","T3 Code"]
    for app in choices {
        let url=URL(fileURLWithPath:"/Applications/"+app+".app")
        if FileManager.default.fileExists(atPath:url.path) {
            NSWorkspace.shared.openApplication(at:url,configuration:NSWorkspace.OpenConfiguration()) { _,error in
                if let error=error {DispatchQueue.main.async {status.title=error.localizedDescription}}
            }
            return
        }
    }
    status.title="App fehlt in Programme"
}

func receive(_ bytes:[UInt8], dry:Bool=false) {
    var i=0
    while i<bytes.count {
        let s=bytes[i]
        i+=1
        if s >= 0xf8 {continue}
        guard [0x80,0x81,0x90,0x91,0xb0,0xb1,0xbf].contains(s), i+1<bytes.count else {return}
        let n=bytes[i], v=bytes[i+1]
        i+=2
        guard n<128,v<128 else {continue}
        if s==0xbf {
            if n==110 && v<3 && !dry {command(v)}
            continue
        }
        let channel=Int(s&1)
        if s&0xf0==0xb0 {if n==123 {panic(channel)};continue}
        let synth=channel==0 ? keys : chimes
        let id=channel*128+Int(n)
        if s&0xf0==0x90 && v>0 && audioOn {
            if !dry && !audioError {
                do {
                    if !engine.isRunning {try engine.start()}
                    synth.startNote(n,withVelocity:v,onChannel:0)
                } catch {status.title="Audio nicht verfügbar";continue}
            }
            playing.insert(id)
        } else {
            if !dry {synth.stopNote(n,onChannel:0)}
            playing.remove(id)
        }
    }
}

func property(_ object:MIDIObjectRef,_ key:CFString) -> String {
    var value:Unmanaged<CFString>?
    guard MIDIObjectGetStringProperty(object,key,&value)==noErr else {return ""}
    return value?.takeRetainedValue() as String? ?? ""
}

func refresh() {
    var current=Set<MIDIEndpointRef>()
    for i in 0..<MIDIGetNumberOfSources() {
        let src=MIDIGetSource(i)
        var entity=MIDIEntityRef(), device=MIDIDeviceRef()
        var offline:Int32=0
        MIDIObjectGetIntegerProperty(src,kMIDIPropertyOffline,&offline)
        guard offline==0, MIDIEndpointGetEntity(src,&entity)==noErr, entity != 0,
              MIDIEntityGetDevice(entity,&device)==noErr, device != 0 else {continue}
        let model=property(device,kMIDIPropertyModel).lowercased()
        let display=property(src,kMIDIPropertyDisplayName).lowercased()
        if (model=="sounddeck" || display.contains("sounddeck")) &&
           property(device,kMIDIPropertyManufacturer).lowercased()=="thimorrow" {
            current.insert(src)
        }
    }
    if current==sources {return}
    panic()
    for src in sources.subtracting(current) {MIDIPortDisconnectSource(port,src)}
    sources.formIntersection(current)
    for src in current.subtracting(sources) where MIDIPortConnectSource(port,src,nil)==noErr {sources.insert(src)}
    status.title=sources.isEmpty ? "Warte auf Sounddeck" : "Sounddeck verbunden"
    item.button?.title=sources.isEmpty ? "♫ ·" : "♫ SD"
}

class Actions:NSObject {
    @objc func toggle(_ sender:NSMenuItem){panic();audioOn.toggle();sender.state=audioOn ? .on : .off}
    @objc func stop(){panic()}
    @objc func quit(){panic();MIDIClientDispose(client);NSApp.terminate(nil)}
}

if CommandLine.arguments.contains("--self-test") {
    try configureAudio()
    receive([0x90,60,95,0x91,60,70,0x90,64,99],dry:true)
    precondition(playing == [60,188,64])
    receive([0x80,60,0,0x91,60,0,0x80,64,0],dry:true)
    precondition(playing.isEmpty)
    let fmt=engine.mainMixerNode.outputFormat(forBus:0)
    try engine.enableManualRenderingMode(.offline,format:fmt,maximumFrameCount:1024)
    try engine.start()
    let buffer=AVAudioPCMBuffer(pcmFormat:fmt,frameCapacity:1024)!
    for cmd:UInt8 in [0x90,0x91] {
        receive([cmd,60,90])
        var peak:Float=0
        for _ in 0..<12 {
            if try engine.renderOffline(1024,to:buffer) == .success {
                for j in 0..<Int(buffer.frameLength) {peak=max(peak,abs(buffer.floatChannelData![0][j]))}
            }
        }
        receive([cmd,60,0])
        print("Offline peak",cmd,peak)
        if peak<0.00001 {exit(2)}
    }
    engine.stop()
    print("MIDI parser and both sound banks OK")
    exit(0)
}

let app=NSApplication.shared
app.setActivationPolicy(.accessory)
let actions=Actions()
item=NSStatusBar.system.statusItem(withLength:NSStatusItem.variableLength)
item.button?.title="♫ ·"
let menu=NSMenu()
menu.addItem(status)
let toggle=menu.addItem(withTitle:"Töne abspielen",action:#selector(Actions.toggle(_:)),keyEquivalent:"")
toggle.target=actions
toggle.state = .on
menu.addItem(withTitle:"Alle Töne stoppen",action:#selector(Actions.stop),keyEquivalent:"").target=actions
menu.addItem(withTitle:"Beenden",action:#selector(Actions.quit),keyEquivalent:"q").target=actions
item.menu=menu
do {try configureAudio()} catch {audioError=true;menu.addItem(withTitle:"Klangbank fehlt",action:nil,keyEquivalent:"")}
if MIDIClientCreateWithBlock(name as CFString,&client,{_ in DispatchQueue.main.async {refresh()}})==noErr &&
    MIDIInputPortCreateWithBlock(client,name as CFString,&port,{list,_ in
        let count=list.pointee.numPackets
        do {
            var ptr=UnsafeRawPointer(list).advanced(by:MemoryLayout<MIDIPacketList>.offset(of: \.packet)!).assumingMemoryBound(to:MIDIPacket.self)
            for _ in 0..<count {
                let length=Int(ptr.pointee.length)
                let payload=UnsafeRawPointer(ptr).advanced(by:MemoryLayout<MIDIPacket>.offset(of: \.data)!)
                let bytes=Array(UnsafeRawBufferPointer(start:payload,count:length))
                DispatchQueue.main.async {receive(bytes)}
                ptr=UnsafePointer(MIDIPacketNext(ptr))
            }
        }
    })==noErr {refresh()} else {status.title="MIDI nicht verfügbar"}
app.run()
