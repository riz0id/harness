import "typespec-python-cli";
import "typespec-access";

using Cli;
using TypeSpecAccess;

namespace Coreutils;

@doc("The version control method may be selected via the --backup option or through the VERSION_CONTROL environment variable.")
enum Backup {
  @aliases("off")
  @doc("never make backups (even if --backup is given)")
  none,

  @aliases("t")
  @doc("make numbered backups")
  numbered,

  @aliases("nil")
  @doc("numbered if numbered backups exist, simple otherwise")
  existing,

  @aliases("never")
  @doc("always make simple backups")
  simple,
}

@doc("UPDATE controls which existing files in the destination are replaced.")
enum Update {
  @doc("the default operation when an --update option is not specified, and results in all existing files in the destination being replaced.")
  all,

  @doc("like the --no-clobber option, in that no files in the destination are replaced, and skipped files do not induce a failure.")
  none,

  @doc("also ensures no files are replaced in the destination, but any skipped files are diagnosed and induce a failure.")
  `none-fail`,

  @doc("the default operation when --update is specified, and results in files being replaced if they're older than the corresponding source file.")
  older,
}

@form
model Rename {
  @doc("File to copy or move.")
  @access(Access.WRITE)
  source: path;

  @doc("Destination name.")
  @access(Access.WRITE)
  dest: path;
}

@form
model MoveInto {
  @count("+")
  @doc("Files to copy or move.")
  @access(Access.WRITE)
  source: path;

  @kind("dir")
  @doc("Directory to put them in.")
  @access(Access.WRITE)
  directory: path;
}

@form
@requires(TargetParams.`target-directory`)
model MoveIntoTarget {
  @count("+")
  @doc("Files to copy or move.")
  @access(Access.WRITE)
  source: path;
}

union TransferForms {
  Rename,
  MoveInto,
  MoveIntoTarget,
}

model BackupParams {
  @long("--backup")
  @valueName("CONTROL")
  @implicit("existing")
  @doc("make a backup of each existing destination file")
  backup?: Backup;

  @short("-b")
  @doc("like --backup but does not accept an argument")
  `backup-simple`?: boolean;

  @short("-S")
  @long("--suffix")
  @valueName("SUFFIX")
  @doc("override the usual backup suffix")
  suffix?: string;
}

model UpdateParams {
  @long("--update")
  @implicit("older")
  @doc("control which existing files are updated")
  update?: Update;

  @short("-u")
  @expands("--update=older")
  @doc("equivalent to --update[=older].")
  `update-older`?: boolean;
}

model TargetParams {
  @short("-t")
  @long("--target-directory")
  @kind("dir")
  @valueName("DIRECTORY")
  @doc("all SOURCE arguments go into DIRECTORY")
  @access(Access.WRITE)
  `target-directory`?: path;

  @short("-T")
  @long("--no-target-directory")
  @doc("treat DEST as a normal file")
  `no-target-directory`?: boolean;
}

model CommonParams {
  @long("--debug")
  @expands("-v")
  @doc("explain how a file is copied.  Implies -v")
  debug?: boolean;

  @long("--strip-trailing-slashes")
  @doc("remove any trailing slashes from each SOURCE argument")
  `strip-trailing-slashes`?: boolean;

  @short("-v")
  @long("--verbose")
  @doc("explain what is being done")
  verbose?: boolean;

  @long("--help")
  @doc("display this help and exit")
  help?: boolean;

  @long("--version")
  @doc("output version information and exit")
  version?: boolean;
}
