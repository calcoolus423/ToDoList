# -*- coding: utf-8 -*-
"""
Created on Sun Nov 15 03:40:36 2026

@author: emiah
"""

from termcolor import colored
import datetime
from math import exp, log, inf

def get_datetime_due_date():

    # ask the user for the due date and store the data in a list
    month, day, year = [int(_) for _ in input(
        "What day is the event due? (mm/dd/yyyy)\n").split("/")]

    ans = ''

    while ans != 'y' or 'n':
        # find out if the event is due at a specific time or just a date
        ans = input("Is this event due at a specific time? (y/n) ").lower()

        # if the event is due at a specific time, get that time
        if ans == 'y':
            hour, minute = [int(_) for _ in input(
                "In military time, when is the event due? (hh:mm)\n"
                ).split(":")]
            break

        # if its not due at any specific time
        # make it due at 4:59PM
        elif ans == 'n':
            hour = 16
            minute = 59
            break
            
    return datetime.datetime(year, month, day, hour, minute)

def get_datetime_asgn_date():

    ans = ''

    while ans != 'y' or 'n':
        ans = input('Was the event assigned today? (y/n) ').lower()
        
        if ans == 'y':
            return datetime.datetime.now()
        
        elif ans == 'n':
            
            ans = ''
            
            # ask the user for the due date and store the data in a list
            month, day, year = [int(_) for _ in input(
                "When was the event assigned? (mm/dd/yyyy)\n").split("/")]
        
            while ans != 'y' or 'n':
                # find out if the event is due at a specific time or just a date
                ans = input("Was this event assigned at a specific time? (y/n) ").lower()
        
                # if the event is due at a specific time, get that time
                if ans == 'y':
                    hour, minute = [int(_) for _ in input(
                        "In military time, when was the event assigned? (hh:mm)\n"
                        ).split(":")]
                    break
        
                # if its not due at any specific time
                # make it due at 4:59PM
                elif ans == 'n':
                    hour = 16
                    minute = 59
                    break
                    
            return datetime.datetime(year, month, day, hour, minute)

# get the time from a specific date to right now in hours
def getDiffInHours(due, now):

    difference_in_time = due - now

    hours = divmod(difference_in_time.total_seconds(), 3600)[0]
    rem = divmod(difference_in_time.total_seconds(), 3600)[1]

    hours += rem / 3600
    return hours

class Event:

    # initialize the event object
    def __init__(self, name='', importance='', bias='',\
                     date='', asgn='', desc='', prereqs=[],\
                     data={}):
        self.progress = 0
        self.name = ''
        self.importance = ''
        self.bias = ''
        self.date = ''
        self.asgn = ''
        self.desc = ''
        self.prereqs = []
        self.bias_switch = 0
        
        # if the data dictionary is not empty
        if len(data) != 0:
            # load the data
            self.name = data['name']
            self.description = data['description']
            self.importance = data['importance']
            self.bias = data['bias']
            self.due = datetime.datetime(year=data['due_date']['year'],\
                month=data['due_date']['month'], day=data['due_date']['day'],\
                hour=data['due_date']['hour'],\
                minute=data['due_date']['minute'])
            self.asgn = datetime.datetime(year=data['asgn_date']['year'],\
                month=data['asgn_date']['month'],\
                day=data['asgn_date']['day'], hour=data['asgn_date']['hour'],\
                minute=data['asgn_date']['minute'])
            self.prereqs = data['prereqs']
            self.progress = data['progress']
            
        else:
            """
            if things are empty, ask;
            else, take in the data
            """
            # name
            if name == '':
                self.setName(input("Event name: "))
            else:
                self.name = name
                
            # description
            if desc == '':
                self.description = input("Description: ")
            else:
                self.description = desc
            
            # importance
            if importance == '':
                self.setImp(input("Event importance: "))
            else:
                self.importance = importance
            
            # bias
            if bias == '':
                self.setBias(input("Event bias: "))
            else:
                self.bias = bias
                
            # date, assumes its a datetime object
            if date == '':
                self.setDueDate()
            else:
                self.due = date
            
            if asgn == '':
                self.setAsgnDate()
            else:
                self.asgn = asgn
                
        # the key is a hash of the events name, the due date,
        # and the assigned date
        self.key = hex(hash(self.name + str(self.due)\
                            + str(self.asgn))\
                            & 0xfffffffffffffffff)[2:]
            
        self.priority = self.getPriority()
        
        # add a bias switch to add randomness as to whether you get to do
        # your fav events first
        # 60% chance you get to do the favorite first
        if int(self.key, 16) % 5 < 3:
            self.bias_switch = 1
        # 40% chance otherwise
        else:
            self.bias_switch = -1
        
    def getAsgnDate(self):
        return self.asgn

    # get the bias of this event
    def getBias(self):
        return self.bias
    
    def getDueDate(self):
        return self.due
    
    def getImp(self):
        return self.importance
    
    def getJSONData(self):
        return {'name': self.name, 'description': self.description,\
                'due_date': {'day': self.due.day, 'month': self.due.month,\
                    'year': self.due.year, 'hour': self.due.hour,\
                    'minute': self.due.minute},\
                'asgn_date': {'day': self.asgn.day, 'month': self.asgn.month,\
                    'year': self.asgn.year, 'hour': self.asgn.hour,\
                    'minute': self.asgn.minute},\
                'importance': self.importance, 'bias': self.bias,\
                'prereqs': self.prereqs, 'progress': self.progress,\
                'key': self.key}
           
    def getKey(self):
        return self.key
    
    def getName(self):
        return self.name
    
    def getPriority(self):
        # initialize that now is right now
        now = datetime.datetime.now()

        """
        priority is defined by
        - importance (1 - e^{2 - time progress * (2 - ln(time progress))})
        ------------------------------------------------------------------
                ln( 1 + ( e^{time until due} / (e^{-bias} + 1) ) )
        importance is negated to create a max sort
        """
        # if the event is 100% complete
        if self.progress >= 1:
            self.progress = 1
            return -0.0
        elif now < self.asgn:
            return -0.0
        else:
            # initialize an adjusted progress variable
            adj_prog = 0
                        
            # get the percentage of time passed
            timeToComp = getDiffInHours(self.due, self.asgn)
            timeWorked = getDiffInHours(now, self.asgn)
            timeProg = timeWorked / timeToComp
            
            m = min(1, timeProg)
            
            if self.progress == 0:
                adj_prog = 0
            elif self.progress < m:
                adj_prog = 2 - log(m)
                adj_prog *= timeProg
                adj_prog /= -self.progress
                adj_prog += 2
                adj_prog = exp(adj_prog)
            else:
                adj_prog = self.progress
            
            denominator = getDiffInHours(self.due, now)
            denominator = exp(denominator)
            denominator /= (exp(self.bias_switch * self.bias) + 1)
            denominator += 1
            denominator = log(denominator)
    
            if denominator == 0:
                return -inf
            else:
                return -1 * (1 - adj_prog) * self.importance / denominator
    
    # get the progress
    def getProgress(self):
        return self.progress
    
    def setAsgnDate(self):
        self.asgn = get_datetime_asgn_date()
        
    def setBias(self, bias):
        self.bias = int(bias)
    
    def setProgress(self, prog):
        self.progress = prog

    def setDueDate(self):
        self.due = get_datetime_due_date()
    
    def setImp(self, imp):
        self.importance = int(imp)
        
    def setKey(self):
        self.key = hex(hash(self.name + str(self.due)\
                            + str(self.asgn))\
                            & 0xfffffffffffffffff)[2:]

    def setName(self, title):
        self.name = title
    
    # compares this event with another based on priority
    # returns true if this event has less priority the other
    def __lt__(self, other):
        
        # if the other is a prereq for this event
        if other.getKey() in self.prereqs:
            print("Other before this")
            # this event has less priority
            return True
        # if this is a prereq for the other event
        elif self.getKey() in other.prereqs:
            print("This before other")
            # the other event has less priority
            return False
        # if this event has less priority
        elif self.getPriority() < other.getPriority():
            # this event has less priority
            return True
        # if the other event has less priority
        elif other.getPriority() < self.getPriority():
            # this event does not have less priority
            return False
        # what remains is that both events have infinite priority, or the same
        # priority, so we move on to other indicators of priority
        # if the other due date is before this due date
        elif other.getDueDate() < self.getDueDate():
            # this has less priority
            return True
        # if the other due date is after this due date
        elif self.getDueDate() < other.getDueDate():
            # the other has less priority
            return False
        # if this and the other's due date's are the same, now we test...
        # if the other assigned date is before this assigned date
        elif other.getAsgnDate() < self.getAsgnDate():
            # this has less priority
            return True
        # if the other assigned date is after this assigned date
        elif self.getAsgnDate() < other.getAsgnDate():
            return False
        # since dates are a poor indicator, we move on to importance and bias
        # if this importance is less than the other's importance
        elif self.importance < other.importance:
            # this has less priority
            return True
        # if the other's importance is less than this importance
        elif other.importance < self.importance:
            # the other has less priority
            return False
        # if this bias is less than the other bias
        elif self.bias < other.bias:
            # this has less priority
            return True
        # if the other's bias is less than this bias
        elif other.bias < self.bias:
            # the other has less priority
            return False
        # if all else fails, we compare names
        # if this name comes after the other name
        elif self.name > other.name:
            # this has less priority
            return True
        # if this name comes before the other name
        elif other.name > self.name:
            # the other has less priority
            return False
        else:
            # otherwise they must be equal and thus not less than
            return False
    
    # compares this event with another based on priority
    # returns true if this event has greater priority than the other
    def __gt__(self, other):
        return self.getPriority() > other.getPriority()

    # compares this event with another based on priority
    # returns true if this event has less or equal priority than the other
    def __le__(self, other):
        return self.getPriority() <= other.getPriority()
    
    # compares this event with another based on priority
    # returns true if this event has greater or equal priority than the other
    def __ge__(self, other):
        return self.getPriority() >= other.getPriority()
    
    # compares this event with another based on priority
    # returns true if this event has equal priority than the other
    def __eq__(self, other):
        return self.getPriority() == other.getPriority()
    
    def __str__(self):
        # progress ticks
        ticks = 30
        timeToComp = getDiffInHours(self.due, self.asgn)
        timeWorked = getDiffInHours(datetime.datetime.now(), self.asgn)
        timeProg = timeWorked / timeToComp
        
        # init the event data to be printed
        msg = ""
        
        # add name
        msg += self.name
        
        # add description
        if self.description != '':
            msg += '\n' + self.description
        
        # add time progress
        msg += f'\n{"Assigned:":<10}' + str(self.asgn)[:-3]
        msg += f'\n{"Due:":<10}' + str(self.due)[:-3]
        
        # draw the clock bar
        if timeProg > 1:
            # if its overdue, draw it in red
            msg += colored('\n[', 'red')
            for i in range(50 // ticks, 100 + 50 // ticks, 100 // ticks):
                if i < timeProg * 100:
                    msg += colored('#', 'red')
                else:
                    msg += colored('-', 'red')
            msg += colored('] ' + str(round(timeProg * 100, 1)) + '%', 'red')
        else:
            # otherwise draw it normally
            msg += '\n['
            for i in range(50 // ticks, 100 + 50 // ticks, 100 // ticks):
                if i < timeProg * 100:
                    msg += '#'
                else:
                    msg += '-'
            msg += '] ' + str(round(timeProg * 100, 1)) + '%'
        
        # add work progress
        msg += '\nProgress: '
        
        # draw the progress bar
        msg += '\n['
        for i in range(50 // ticks, 100 + 50 // ticks, 100 // ticks):
            if i < self.progress * 100:
                msg += '#'
            else:
                msg += '-'
        msg += '] ' + str(round(self.progress * 100, 1)) + '%'
        
        # add importance and bias
        msg += '\nImportance: ' + str(self.importance)
        msg += '\tBias: ' + str(self.bias)
        # add priority
        msg += '\nPriority: ' + str(round(-self.getPriority(), 5))
        
        return msg
