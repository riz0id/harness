import "typespec-python-cli";
import "./coreutils.tsp";
import "./result.tsp";

using Cli;
using Coreutils;

model Overwrite {
  @short("-f")
  @long("--force")
  @doc("do not prompt before overwriting")
  force?: boolean;

  @short("-i")
  @long("--interactive")
  @doc("prompt before overwrite")
  interactive?: boolean;

  @short("-n")
  @long("--no-clobber")
  @doc("do not overwrite an existing file")
  `no-clobber`?: boolean;
}

@command("mv")
@summary("Rename SOURCE to DEST, or move SOURCE(s) to DIRECTORY.")
@forms(TransferForms)
@returns(CommandResult)
@note("If you specify more than one of -i, -f, -n, only the final one takes effect.")
model Mv {
  ...BackupParams;
  ...UpdateParams;
  ...TargetParams;
  ...CommonParams;

  @long("--exchange")
  @doc("exchange source and destination")
  exchange?: boolean;

  ...Overwrite;

  @long("--no-copy")
  @doc("do not copy if renaming fails")
  `no-copy`?: boolean;

  @short("-Z")
  @long("--context")
  @doc("set SELinux security context of destination file to default type")
  context?: boolean;
}
