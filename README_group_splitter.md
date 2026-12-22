# Student Group Splitter

This command-line program takes student names and randomly splits them into a chosen number of groups. Group sizes differ by at most one.

## Usage

Start the program with:

```
python group_students.py
```

Type one student name per line. Press Enter on an empty line to finish the names. Then type the number of groups.

Example session:

```
Enter a student name (empty line to finish): Ayşe Yılmaz
Enter a student name (empty line to finish): Mehmet Kaya
Enter a student name (empty line to finish): Elif Demir
Enter a student name (empty line to finish): 
How many groups? 2
Group 1:
  Elif Demir
  Ayşe Yılmaz
Group 2:
  Mehmet Kaya
```

If the number of groups is not a whole number of at least 1, the program shows an error and asks again.
