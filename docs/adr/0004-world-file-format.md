# Separate the saved world format from the running railway

Store each world as indented JSON so operators can inspect and compare
files and other tools can generate them. Give the format its own version
so file compatibility can evolve independently of software releases.
Parsing at load time lets the tracking logic use a representation suited
to frequent sensor updates without tying the file format to that choice.

The file holds configuration, including the train roster. Tracking a
different train changes only the running session, so it leaves the saved
world unchanged and never prompts the operator to save.
