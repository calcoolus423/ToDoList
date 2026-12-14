# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 05:30:52 2026

@author: emiah
"""

from event import Event
import json

class ToDoList:
    
    def __init__(self, tdl=[], fileName=""):
        if not isinstance(tdl, list) or not tdl:
            # initialize the to do list
            self.tdl = []
        # the tdl that was passed has events in it
        else:
            # so set the list
            self.tdl = tdl
        # define the json file name
        self.jsonFile = fileName
        # load the elements from the json file to the to do list
        self.load()
        # update the json file, publishing sorts the list
        self.publish()
        
    def add(self, event=None):
        self.add_auto(event)
        
        # sort the to do list
        self.sort()
        
    # add an event to the list, then sort the list
    def add_auto(self, event=None):
        # if there is no event
        if event is None:
            # create a new event to add
            event = Event()
        # add the event to the to do list
        self.tdl.append(event)
        
    def clear(self):
        # get confirmation
        
        
        """
        DO NOT PUBLISH ANY OF THIS, THE USER SHOULD DO THAT THEMSELVES
        """
        
    def complete(self, name=''):
        
        event = self._findEvent(name)
            
        # remove the event from the to do list
        self.tdl.remove(event)
        
        # go through all the other events
        for other in self.tdl:
            if event.key in other.prereqs:
                # remove the event key from their prereqs
                other.prereqs.remove(event.key)
                
        print("\nCompleted!")
        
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
    def publish(self, file_name=None):
        # default value for file_name should be self's json file
        if file_name == None:
            file_name = self.jsonFile
        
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
        
    def read(self):
        self.load()
        self.top3()
    
    # print the whole to do list to the terminal
    def show(self):
        print(self)
    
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
                event.getPriority(), event.getDueDate(), event.getAsgnDate(),
                event.importance, event.bias, event.name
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
    
    def sortByDueDate(self):
        # make a copy list
        cl = [event for event in self.tdl]
        
        # proceed with insertion sort
        for i in range(1, len(cl)):
            key = cl[i]
            j = i - 1
            
            while j >= 0 and cl[j] > key:
                cl[j + 1] = cl[j]
                j -= 1
                
            cl[j + 1] = key
        
    def top(self, num=1):
        try:
            # ensure we pass the proper type
            num = int(num)
        except(TypeError):
            print("Invalid argument in 'top'")
        
        if num > len(self.tdl):
            num = len(self.tdl)
        
        for i in range(num):
            if i != num - 1:
                print(f"{i+1}. {self.tdl[i]}\n")
            else:
                print(f"{i+1}. {self.tdl[i]}")
        
    # print the top three items on the to do list to the terminal
    def top3(self):
        self.top(3)
    
    def update(self):
        self.sort()
        self.publish()
        self.top3()
    
    def updateAD(self, name=""):
        event = self._findEvent(name)
                   
        old_key = event.key
                    
        event.setAsgnDate()
        
        event.setKey()
        
        # go replace all the keys
        for other in self.tdl:
            if old_key in other.prereqs:
                other.prereqs.remove(old_key)
                other.prereqs.append(event.key)
                
        self.update()
        
    def updateBias(self, name=''):
        event = self._findEvent(name)
        
        ans = ''
        while ans == '':
            ans = input("What's the updated bias? ")
            
            if not 1 <= int(ans) <= 3:
                print("Invalid entry")
                ans = ''
            else:
                bias = int(ans)
                
        event.setBias(bias)
    
    def updateDD(self, name=""):
        event = self._findEvent(name)
        
        old_key = event.key
                    
        event.setDueDate()
        
        event.setKey()
        
        # go replace all the keys
        for other in self.tdl:
            if old_key in other.prereqs:
                other.prereqs.remove(old_key)
                other.prereqs.append(event.key)
                
        self.update()
    
    def updateImportance(self, name=''):
        event = self._findEvent(name)
        
        ans = ''
        while ans == '':
            ans = input("What's the updated importance? ")
            
            if not 1 <= int(ans) <= 3:
                print("Invalid entry")
                ans = ''
            else:
                imp = int(ans)
        
        event.setImp(imp)
        self.update()
        
    def updateName(self, og_name=""): 
        event = self._findEvent(og_name)
        
        new_name = input("Enter the new name for this event: ")
        old_key = event.key
        
        event.name = new_name
        
        event.setKey()
        
        # go replace all the keys
        for other in self.tdl:
            if old_key in other.prereqs:
                other.prereqs.remove(old_key)
                other.prereqs.append(event.key)
                
        self.update()
        
    def updateProgress(self, name=""):
        event = self._findEvent(name)
        
        ans = ''
        while ans == '':
            ans = input("What's the updated progress? ")
            
            if not 0 <= float(ans) <= 1:
                print("Invalid entry")
                ans = ''
            else:
                progress = float(ans)
        
        event.setProgress(progress)
        self.update()
    
    def _findEvent(self, name=''):
        ans = ''
        
        # if the og_name is empty, fill it in
        if name == '':
            name = input("Which event do you want to choose: ")
        
        # find matches for all the events with that name
        matches = [event for event in self.tdl if event.name == name]
        
        for m in matches:
            print(m)
        
        if len(matches) == 0:
            print("No matches found")
            return
        
        # if there is only one match
        elif len(matches) == 1:
            # set the event variable to the item in matches
            event = matches[0]
                    
        # else there's more than one match
        else:
            while ans != 'c':
                count = 0
                for e in matches:
                    count += 1
                    print(f'{count}.', e)
                ans = input("Choose an event"+\
                            " (c to cancel): ").lower()
        
                if ans == 'c' or not ans.isdigit():
                    return
        
                if not 1 <= int(ans) <= len(matches):
                    print("Invalid input")
                    return
                else:
                    event = matches[int(ans) - 1]
                    break
        
        return event
    
    def __str__(self):
        msg = ''
        count = 1
        for i in self.tdl:
            msg += str(count) + ". " + str(i) + '\n'
            if count != len(self.tdl):
                msg += '\n'
            count += 1
        return msg[:-1]