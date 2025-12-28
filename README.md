# Textree
Much of my workflow now days, requires brainstorming and using LLMs to decide on the project architecture and file structure, the final output is usually a textfile that is a tree diagram for the project skeleton, this project helps automate my workflow via turning that textfile automatically into an apropriate directory, this project also aims to introduce me into the process of turning python projects into pip packatges and build tools hence why I am intending on making it available on pipy.

## Install
clone the repository and build the package from there, will publish the package into pipy when finished with it.
```bash
git clone https://github.com/Sycritz/Textree
cd Textree
pip install -e .
```

## Usage
```bash
txtree project_structure.txt -o ~/projects/new_project
```

## Format
First version of the project supports the following format
```
project/
  src/
    main.py
    utils.py
  tests/
    test_main.py
  README.md
```
