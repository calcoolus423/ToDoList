# -*- coding: utf-8 -*-
"""
Created on Sun Nov 29 16:35:32 2026

@author: emiah
"""

import inspect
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
            'add': (self.tdl.add, []),
            'complete': (self.tdl.complete, [str]),
            'finish': (self.tdl.complete, [str]),
            'help': (self._help, [str]),
            'ls': (self.tdl.show, []),
            'publish': (self.tdl.publish, []),
            'quit': (self._turnOff, []),
            'show': (self.tdl.show, []),
            'top': (self.tdl.top, [int]),
            'update': {
                'default': (self.tdl.update, []),
                'ad': (self.tdl.updateAD, [str]),
                'bias': (self.tdl.updateBias, [str]),
                'dd': (self.tdl.updateDD, [str]),
                'imp': (self.tdl.updateImportance, [str]),
                'name': (self.tdl.updateName, [str]),
                'pr': (self.tdl.updateProgress, [str])
                }
            }
        
        # display the top 3 items on the to do list
        self.tdl.top3()
    
    '''
    written by ChatGPT
    '''
    def getCommand(self):
        # get command and arguments
        user_cmd = shlex.split(input("\n>> "))
    
        # if there was no entry just return and try again
        if not user_cmd:
            return

        commands = self._parseCommand(user_cmd)

        
        try:
            # unpack the function and argument types
            func, types = commands

            # determine the number of required arguments
            signature = inspect.signature(func)
            required = sum(
                p.default == inspect.Parameter.empty
                for p in signature.parameters.values()
            )
        
            # check the number of arguments
            if not required <= len(user_cmd) <= len(types):
                print("Invalid number of arguments")
                return
        
            # convert arguments to their respective types
            args = [t(arg) for t, arg in zip(types, user_cmd)]
        
            # execute the function
            func(*args)
        
        except (AttributeError, ValueError, TypeError):
            print("Invalid arguments")
            return
    
    def isRunning(self):
        return self.running
    
    '''
    written by ChatGPT
    '''
    def _parseCommand(self, user_cmd):
        # initialize the commands dictionary
        commands = self.commands
        
        # iterate through the command until a tuple is found
        while isinstance(commands, dict):
            
            # if there are no more commands
            if not user_cmd:
                # see if the default can be used
                if 'default' in commands:
                    commands = commands['default']
                    break
                else:
                    print("Incomplete command")
                    return
                
            # get the next command
            # and remove it from the command list
            cmd = user_cmd.pop(0)
            
            # check if the command exists
            if cmd not in commands:
                print("Invalid command")
                return
            
            # move deeper into the dictionary
            commands = commands[cmd]
        
        return commands
    
    def _help(self, user_cmd=''):
        if user_cmd == '':
            print(self.commands.keys())
        else:
            user_cmd = shlex.split(user_cmd)
            result = self.commands
            try:
                for cmd in user_cmd:
                    result = result[cmd]
            except:
                print("Improper command")
                return
            
            try:
                print(result.keys())
            except (TypeError):
                print("Improper help call")
                return
    
    def _turnOff(self):
        self.running = False