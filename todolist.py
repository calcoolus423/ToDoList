# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 05:30:52 2026

@author: emiah
"""

from event import Event
import json

class ToDoList:
    
    def __init__(self, fileName):
        # initialize the to do list
        self.tdl = []
        # define the json file name
        self.jsonFile = fileName
        # load the elements from the json file to the to do list
        self.load()
        # update the json file, publishing sorts the list
        self.publish()
        
    def add(self, event=None):
        # if there is no event
        if event is None:
            # create a new event to add
            event = Event()
        # add the event to the to do list
        self.tdl.append(event)
        
        # sort the to do list
        self.sort()
        
    # add an event to the list, then sort the list
    def add_auto(self, event=None):
        if event is None:
            event = Event()
        self.tdl.append(event)
            
    def complete(self, name):
        # initialize an answer string
        str_ans = ''
        # list of indices that match
        index = []
        # list of matches
        matches = []      
        # initialize a numerical answer
        num_ans = -1
                
        # for every event in the to do list
        for i in range(len(self.tdl)):
            if name == self.tdl[i].name:
                matches.append(self.tdl[i])
                index.append(i)
        
        # if there are no matches
        if len(matches) == 0:
            print("No matches")
            return
        else:
            # zip the matches and their indices
            match_place = list(zip(matches, index))
            
            # print all the matches
            for i in range(len(match_place)):
                print(str(i + 1) + '.', match_place[i][0])
                
            # while loop to ask a y/n question
            while str_ans != 'y' and str_ans != 'n':
                # if there's only one name match
                if num_ans == 'c':
                    break
                elif len(matches) == 1:
                    str_ans = input("Complete this task and remove it from \
the list? (y/n) ").lower()
                    if str_ans == 'y':
                        self.tdl.remove(match_place[0][0])
                    if str_ans == 'n':
                        break
                else:
                    while num_ans == -1:
                        num_ans = input("Which event should be completed?" +\
                                        "(Type 'c' to cancel)").lower()
                        if num_ans == 'c':
                            break
                        elif int(num_ans) >= 1 and int(num_ans) < len(matches):
                            num_ans = int(num_ans)
                            print("Completing: ")
                            print(matches[num_ans - 1])
                            self.tdl.remove(match_place[num_ans - 1][0])
                            num_ans = 'c'
                            break
                        else:
                            print("Invalid input")
                            num_ans == -1
        
    def getEventFromKey(self, inputKey):
        keys = [i.key for i in self.tdl]
        return self.tdl[keys.index(inputKey)]
          
    def load(self):
        with open(self.jsonFile, "r") as f:
            # store all the data of the json file into a single variable
            data = json.load(f)
            # store every event in the tdl
            for event in data["to_do_list"]:
                self.add_auto(Event(data=event))
            self.sort()
        
    # write the whole to do list to the json file
    def publish(self, file_name="to_do_list.json"):
        # sort the to do list
        self.sort()
        
        # initialize a list of data
        data = {'to_do_list': []}
        
        # for every event in this to do list
        for event in self.tdl:
            # append the json data to the data list
            data['to_do_list'].append(event.getJSONData())
            
        with open(file_name, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
            
        print("Wrote to file!")
    
    """
    Written by ChatGPT
    """
    def sort(self):
        # Map event keys to their corresponding events
        events = {event.key: event for event in self.tdl}
    
        # Count outstanding prerequisites for each event
        indegree = {}
        # for each event in the tdl
        for event in self.tdl:
            indegree[event.key] = sum(
                1 for prereq in event.prereqs
                if prereq in events
            )
    
        # Events with no outstanding prerequisites
        available = [
            event for event in self.tdl
            if indegree[event.key] == 0
        ]
    
        sorted_tdl = []
    
        while available:
    
            # Select the highest-priority available event.
            # getPriority() returns a negative priority,
            # so ascending order puts higher priorities first.
            available.sort(key=lambda event: (
                event.getPriority(),
                event.getDueDate(),
                event.getAsgnDate(),
                event.importance,
                event.bias,
                event.name
            ))
    
            event = available.pop(0)
            sorted_tdl.append(event)
    
            # Find events that depend on this event
            for dependent in self.tdl:
                if event.key in dependent.prereqs:
                    indegree[dependent.key] -= 1
    
                    # If all prerequisites are satisfied,
                    # this event becomes available
                    if indegree[dependent.key] == 0:
                        available.append(dependent)
    
        # Check whether every event was successfully sorted
        if len(sorted_tdl) != len(self.tdl):
            raise ValueError(
                "Circular dependency detected in to-do list."
            )
    
        self.tdl = sorted_tdl
    
    def top(self, num=1):
        if num > len(self.tdl):
            num = len(self.tdl)
        
        for i in range(num):
            print(f"{i+1}.", self.tdl[i])
        
    # print the top three items on the to do list to the terminal
    def top3(self):
        self.top(3)
    
    def update(self):
        self.sort()
        self.publish()
        self.top3()
    
    # print the whole to do list to the terminal
    def show(self):
        print(self)
    
    def __str__(self):
        msg = ''
        count = 1
        for i in self.tdl:
            msg += str(count) + ". " + str(i) + '\n'
            count += 1
        return msg[:-2]