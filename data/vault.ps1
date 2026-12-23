#Requires -Version 7.4
param([ValidateSet("seal", "verify")][string]$Mode)
$ErrorActionPreference = "Stop"
$reader = [IO.BinaryReader]::new([Console]::OpenStandardInput())
$writer = [Console]::OpenStandardOutput()
$key = $reader.ReadBytes(32)
$nonce = $reader.ReadBytes(12)
$size = $reader.ReadInt32()
$data = $reader.ReadBytes($size)
if ($data.Length -ne $size) { throw "Short input" }
$buffer = [byte[]]::new($size)
$aes = [Security.Cryptography.AesGcm]::new($key, 16)
try {
    if ($Mode -eq "seal") {
        $tag = [byte[]]::new(16)
        $aes.Encrypt($nonce, $data, $buffer, $tag)
        $writer.Write($buffer, 0, $size)
        $writer.Write($tag, 0, $tag.Length)
    } else {
        $tag = $reader.ReadBytes(16)
        $aes.Decrypt($nonce, $data, $tag, $buffer)
        $digest = [Security.Cryptography.SHA256]::HashData($buffer)
        $writer.Write($digest, 0, $digest.Length)
    }
} finally {
    $aes.Dispose()
    [Array]::Clear($key)
    [Array]::Clear($buffer)
    [Array]::Clear($data)
}
