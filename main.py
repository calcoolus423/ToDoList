# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 03:40:13 2026

@author: emiah
"""

from shell import Shell

# initialize the shell
myShell = Shell()

# while the shell is running
while myShell.isRunning():
    # get the next command
    myShell.getCommand()