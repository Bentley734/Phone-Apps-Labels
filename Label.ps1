param([ValidateSet('Install','Status','Restore')][string]$Action='Status')
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$archive=Join-Path (Split-Path -Parent $PSScriptRoot) 'data.rpf'
if((Get-Item -LiteralPath $archive).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked game file'}
$start=301285376L
$size=4032
$stock='06ca782cf332ea8410d00d184022af098d4f978bd9b5a04ec80142401b546add'
$new='819eedcf00893b4370422e6b5be42bebcc09f6120212ebe4b687f6e70a43a6fd'
function Get-LabelDigest([byte[]]$bytes){
 $h=[Security.Cryptography.SHA256]::Create()
 try{return [BitConverter]::ToString($h.ComputeHash($bytes)).Replace('-','')}finally{$h.Dispose()}
}
function Read-LabelBlock($handle) {
 $handle.Position=$start
 $bytes=[byte[]]::new($size)
 if($handle.Read($bytes,0,$size) -ne $size){throw 'Incomplete read'}
 return ,$bytes
}
if($Action -ne 'Status'){
$backup=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'original.zlib'))
$replacement=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'label.zlib'))
if((Get-LabelDigest $backup) -ne $stock -or (Get-LabelDigest $replacement) -ne $new){throw 'Label package or backup changed.'}
}
if($Action -eq 'Status'){$access=[IO.FileAccess]::Read;$share=[IO.FileShare]::ReadWrite}
else{
 if(Get-Process -Name 'vodka*',Americas,larp -ErrorAction SilentlyContinue){throw 'Close VODKA first.'}
 $access=[IO.FileAccess]::ReadWrite;$share=[IO.FileShare]::None
}
$handle=[IO.File]::Open($archive,[IO.FileMode]::Open,$access,$share)
try{
 if($handle.Length -ne 481544304L){throw 'Different game archive'}
 $before=Read-LabelBlock $handle
 $old=Get-LabelDigest $before
 if($old -ne $stock -and $old -ne $new){throw 'Different home layout. No changes made.'}
 if($Action -eq 'Status'){if($old -eq $stock){'Original home label'}else{'Updated home label'};return}
 if($Action -eq 'Install'){$want=$new;$payload=$replacement}else{$want=$stock;$payload=$backup}
 if($old -ne $want){
  try{
   $handle.Position=$start
   $handle.Write($payload,0,$size)
   $handle.Flush($true)
   if((Get-LabelDigest (Read-LabelBlock $handle)) -ne $want){throw 'Failed verification'}
  }catch{
   $handle.Position=$start
   $handle.Write($before,0,$size)
   $handle.Flush($true)
   if((Get-LabelDigest (Read-LabelBlock $handle)) -ne $old){throw 'Rollback failed. Do not start the game.'}
   throw
  }
 }
 "$Action verified"
}finally{$handle.Dispose()}
