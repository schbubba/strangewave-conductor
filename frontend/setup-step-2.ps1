Import-Module WebAdministration

$SiteName = "LocalHttpsProxy"

Clear-WebConfiguration `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules"

Add-WebConfiguration `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules" `
  -value @{
    name = "ReverseProxy"
    patternSyntax = "ECMAScript"
    stopProcessing = "true"
  }

Set-WebConfigurationProperty `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules/rule[@name='ReverseProxy']/match" `
  -name "url" `
  -value "(.*)"

Set-WebConfigurationProperty `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules/rule[@name='ReverseProxy']/action" `
  -name "type" `
  -value "Rewrite"

Set-WebConfigurationProperty `
  -pspath "MACHINE/WEBROOT/APPHOST/$SiteName" `
  -filter "system.webServer/rewrite/rules/rule[@name='ReverseProxy']/action" `
  -name "url" `
  -value "http://127.0.0.1:8100/{R:1}"

iisreset
