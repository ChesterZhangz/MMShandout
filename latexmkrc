# Overleaf compiles from the root of the project and reads only this file.
# A document is written against the folder of its project (the nearest folder
# above it that has a build.sh: 2026Fall, ExerciseVII, styles/specimen, ...)
# and the shared styles; the local build scripts put both on TEXINPUTS, and
# this file does the same for the main file named on the command line.
# Set the compiler to XeLaTeX in the Overleaf menu.
use Cwd qw(getcwd abs_path);
use File::Basename qw(dirname);

my $root = getcwd();
my $project = '';
foreach my $arg (@ARGV) {
  next if $arg =~ /^-/ or $arg !~ /\.tex$/;
  my $dir = dirname(abs_path($arg) // "$root/$arg");
  while (length($dir) > length($root)) {
    if (-e "$dir/build.sh") { $project = $dir; last; }
    $dir = dirname($dir);
  }
}
my @path = ('.');
push @path, $project if $project ne '';
push @path, "$root/styles";
$ENV{TEXINPUTS} = join(':', @path) . ':' . ($ENV{TEXINPUTS} // '');
$pdf_mode = 5;
