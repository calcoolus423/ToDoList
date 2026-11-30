# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 16:35:32 2026

@author: emiah
"""

import shlex
from todolist import ToDoList

class Shell:
    def __init__(self, fileName='to_do_list.json'):
        # set the shell running upon initialization
        self.running = True
        
        # initialize a to do list for the shell to interact with
        self.tdl = ToDoList(fileName=fileName)

        # define a dictionary that holds commands, some may be repeats, like
        # 'ls' and 'show', and that's okay
        self.commands = {
            'ls': (self.tdl.show, []),
            'publish': (self.tdl.publish, []),
            'quit': (self._turnOff, []),
            'show': (self.tdl.show, []),
            'top': (self.tdl.top, [int]),
            'update': {
                'ad': (self.tdl.updateAD, [str]),
                'dd': (self.tdl.updateDD, [str]),
                'name': (self.tdl.updateName, [str]),
                'progress': (self.tdl.updateProgress, [str, float])
                }
            }
        
        # display the top 3 items on the to do list
        self.tdl.top3()
    
    '''
    written by ChatGPT
    '''
    def getCommand(self):
        # get command and arguments
        command = shlex.split(input(">> "))
    
        # if there was no entry just return and try again
        if not command:
            return
        
        # initialize the commands dictionary
        commands = self.commands
        
        # iterate through the command until a tuple is found
        while isinstance(commands, dict):
            # get the next command
            # and remove it from the command list
            cmd = command.pop(0)
            
            # check if the command exists
            if cmd not in commands:
                print("Invalid command")
                return
            
            # move deeper into the dictionary
            commands = commands[cmd]
        
        # unpack the function and argument types
        func, types = commands
        
        try:
            # convert arguments to their respective types
            # note the variable command (not commands) holds the variables to
            # be passed into the function
            args = [t(arg) for t, arg in zip(types, command)]
            func(*args)
    
        except (ValueError, TypeError):
            print("Invalid arguments")
        
    def isRunning(self):
        return self.running
            
    def _turnOff(self):
        self.running = False