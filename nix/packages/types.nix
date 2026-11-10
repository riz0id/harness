{
  writeShellApplication,
  lib,
  model-io-types,
  sandbox-types,
  tool-io-types,
}:

writeShellApplication {
  name = "types";
  text = ''
    ${lib.getExe model-io-types}
    ${lib.getExe sandbox-types}
    ${lib.getExe tool-io-types}
  '';
}
