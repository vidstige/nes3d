;;; -*- tab-width: 2 -*-
;;; Animates pre-rendered 3D frames as a 4x8 grid of 8x16 sprites over
;;; a static background.

  .inesprg 1                    ; 16KB PRG
  .ineschr 1                    ; 8KB CHR
  .inesmap 0                    ; NROM
  .inesmir 1

  .include "anim.inc"           ; FRAMES, FRAME_DELAY

PPUCTRL = %10110000             ; NMI on, 8x16 sprites, background at $1000
PPUMASK = %00011110             ; sprites and background, no left clipping

  .zp
LookupPointer .rs 2
Counter       .rs 1
Frames        .rs 1             ; incremented by NMI

  .code
  .bank 0
  .org $C000

RESET:
  SEI
  CLD
  LDX #$FF
  TXS
  INX
  STX $2000                     ; NMI off
  STX $2001                     ; rendering off
  BIT $2002
VBlankWait1:                    ; PPU needs two frames to warm up
  BIT $2002
  BPL VBlankWait1

  LDA #$FF                      ; y = $FF hides a sprite
HideSprites:
  STA $0200, X
  INX
  BNE HideSprites

VBlankWait2:
  BIT $2002
  BPL VBlankWait2

LoadPalettes:
  LDA $2002                     ; reset PPU address latch
  LDA #$3F
  STA $2006
  LDA #$00
  STA $2006
  LDX #$00
LoadPalettesLoop:
  LDA Palette, X
  STA $2007
  INX
  CPX #$20
  BNE LoadPalettesLoop

LoadNametable:
  LDA $2002
  LDA #$20
  STA $2006
  LDA #$00
  STA $2006
  LDA #LOW(Nametable)
  STA LookupPointer
  LDA #HIGH(Nametable)
  STA LookupPointer+1
  LDX #4                        ; 1024 bytes: names and attributes
  LDY #0
LoadNametableLoop:
  LDA [LookupPointer], Y
  STA $2007
  INY
  BNE LoadNametableLoop
  INC LookupPointer+1
  DEX
  BNE LoadNametableLoop

  ;; Sprite i goes at x = $60 + 8 * (i % 8), y = $60 + 16 * (i / 8).
  ;; X holds 4 * i, the sprite's offset in OAM.
  LDX #$00
PlaceLoop:
  TXA
  AND #%00011100
  ASL A
  ADC #$60
  STA $0203, X
  TXA
  AND #%01100000
  LSR A
  ADC #$60
  STA $0200, X
  INX
  INX
  INX
  INX
  CPX #$80
  BNE PlaceLoop

  LDA #0                        ; $2006 writes moved the scroll
  STA $2005
  STA $2005
  LDA #PPUCTRL
  STA $2000
  LDA #PPUMASK
  STA $2001

Init:
  LDA #0
  STA Counter
  LDA #LOW(Lookup)
  STA LookupPointer
  LDA #HIGH(Lookup)
  STA LookupPointer+1

Forever:
  LDX #$00                      ; OAM offset
  LDY #$00                      ; lookup offset
  CLC
SpriteLoop:
  LDA [LookupPointer], Y        ; tile index
  STA $0201, X
  INY
  LDA [LookupPointer], Y        ; attributes
  STA $0202, X
  TXA
  ADC #$04
  TAX
  INY
  CPY #$40
  BNE SpriteLoop

  ;; Next write happens right after an NMI, so a DMA never sees a
  ;; half written table.
  LDX #FRAME_DELAY
WaitFrame:
  LDA Frames
WaitNMI:
  CMP Frames
  BEQ WaitNMI
  DEX
  BNE WaitFrame

  CLC
  LDA LookupPointer
  ADC #$40
  STA LookupPointer
  LDA LookupPointer+1
  ADC #$00
  STA LookupPointer+1

  INC Counter
  LDA Counter
  CMP #FRAMES
  BNE Forever
  JMP Init

NMI:
  PHA
  LDA #$00                      ; OAM DMA from $0200
  STA $2003
  LDA #$02
  STA $4014
  INC Frames
  PLA
  RTI

Nametable:
  .incbin "nametable.bin"

;; Four background palettes, then four sprite palettes.
Palette:
  .incbin "palette.bin"

  .bank 1
  .org $E000

;; One 64 byte entry per frame: (tile, attributes) for each of 32 sprites.
Lookup:
  .incbin "lookup.bin"

  .org $FFFA
  .dw NMI
  .dw RESET
  .dw 0                         ; IRQ

  .bank 2
  .org $0000
  .incbin "chr0.chr"
  .org $1000
  .incbin "chr1.chr"
