# ================================
# CONFIG
# ================================
$SiteName     = "LocalHttpsProxy"
$HostName     = "localhost"
$ProxyTarget  = "http://127.0.0.1:8100"
$CertFolder   = "$env:USERPROFILE\.certs"
$CertName     = "localhost"
$PfxPassword  = "devpassword"   # fine for local dev

# ================================
# PREP
# ================================
New-Item -ItemType Directory -Force -Path $CertFolder | Out-Null
Set-Location $CertFolder

Write-Host ">> Generating trusted localhost certificate..."
mkcert $HostName | Out-Null

# Find generated certs
$Pem  = Get-ChildItem *.pem | Where-Object { $_.Name -notlike "*key*" } | Select-Object -First 1
$Key  = Get-ChildItem *-key.pem | Select-Object -First 1

if (-not $Pem -or -not $Key) {
    Write-Error "Certificate files not found"
    exit 1
}

Write-Host ">> Converting PEM to PFX..."
openssl pkcs12 -export `
  -out "$CertName.pfx" `
  -inkey $Key.Name `
  -in $Pem.Name `
  -password pass:$PfxPassword

# ================================
# IMPORT CERT
# ================================
Write-Host ">> Importing certificate into LocalMachine store..."
Import-PfxCertificate `
  -FilePath "$CertFolder\$CertName.pfx" `
  -CertStoreLocation Cert:\LocalMachine\My `
  -Password (ConvertTo-SecureString $PfxPassword -AsPlainText -Force) | Out-Null

# ================================
# IIS SETUP
# ================================
Import-Module WebAdministration

Write-Host ">> Creating IIS site..."

if (Test-Path "IIS:\Sites\$SiteName") {
    Remove-WebSite -Name $SiteName
}

New-Item "C:\inetpub\$SiteName" -ItemType Directory -Force | Out-Null

New-WebSite `
  -Name $SiteName `
  -Port 443 `
  -HostHeader $HostName `
  -PhysicalPath "C:\inetpub\$SiteName" `
  -Ssl | Out-Null

# Bind cert
$Cert = Get-ChildItem Cert:\LocalMachine\My | Where-Object { $_.Subject -like "*CN=$HostName*" } | Select-Object -First 1
New-Item "IIS:\SslBindings\0.0.0.0!443!$HostName" -Value $Cert | Out-Null

# ================================
# ENABLE ARR PROXY
# ================================
Write-Host ">> Enabling ARR proxy..."
Set-WebConfigurationProperty `
  -pspath 'MACHINE/WEBROOT/APPHOST' `
  -filter 'system.webServer/proxy' `
  -name 'enabled' `
  -value 'True'

# ================================
# REVERSE PROXY RULE
# ================================
Write-Host ">> Adding reverse proxy rule..."

$Rule = @"
<rule name="ReverseProxy" stopProcessing="true">
  <match url="(.*)" />
  <action type="Rewrite" url="$ProxyTarget/{R:1}" />
</rule>
"@

Set-WebConfigurationProperty `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules" `
  -name "." `
  -value @{ innerXml = $Rule }

iisreset

Write-Host ""
Write-Host "========================================"
Write-Host " HTTPS reverse proxy ready"
Write-Host " https://localhost  →  $ProxyTarget"
Write-Host "========================================"
