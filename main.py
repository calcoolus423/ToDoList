# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 03:40:13 2026

@author: emiah
"""

from todolist import ToDoList
    
# on startup, load all the events from the json file to a heap

# if the user wants to add a new event
#       make a new event
#       save the event or the event's data
#       load the information to the json file
# if the user wants to finish an event
#       find it in the heap
#       get all the event data
#       remove it from the heap
#       use the stored data to remove the event from the json file

# make the to do list
tdl = ToDoList("to_do_list.json")

# display the list
tdl.top3()
