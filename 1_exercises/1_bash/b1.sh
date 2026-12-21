
#!/bin/bash

dirs := a b c d
files := $(foreach d, $(dirs), $(wildcard $(dir)/*))
