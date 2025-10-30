# -*- coding: utf-8 -*-
"""
@author: Rolf van Lieshout

Student : Mehrshad Ghorbanisharif
Student ID : 20731137
Date: September 2025

"""

import numpy as np
import math   
import os
import matplotlib.pyplot as plt
import random
import time
import csv
import pandas as pd

random.seed (0)
class Point2D: 
    """Class for representing a point in 2D space"""
    def __init__(self,id,x,y):
        self.id = id
        self.x = x
        self.y = y
    
    #method that computes the rounded euclidian distance between two 2D points
    def getDistance(c1,c2): 
        dx = c1.x-c2.x
        dy = c1.y-c2.y
        return math.sqrt(dx**2+dy**2)

class TSP:
    """
    Class for representing a Traveling Salesman Problem
    
    Attributes
    ----------
    nCities : int
        the number of cities
    cities : list of ints
        the cities, all represented by integers
    distMatrix : 2D array
        matrix with all distances between cities. Distance between city i and city j is distMatrix[i-1][j]
    
    """
    def __init__(self,tspFileName):
        """
        Reads a .tsp file and constructs an instance. 
        We assume that it is an Euclidian TSP

        Parameters
        ----------
        tspFileName : str
            name of the file
        """
        points = list() #add all points to list
        f = open(tspFileName)
        for line in f.readlines()[6:-1]: #start reading from line 7, skip last line
            asList = line.split()
            floatList = list(map(float,asList))

            id = int(floatList[0])-1 #convert to int, subtract 1 because Python indices start from 0
            x = floatList[1]
            y = floatList[2]

            c = Point2D(id,x,y)
            points.append(c)
            
           
        f.close()
        
        self.points = points
        
        print("Read in all points, start computing distance matrix")

        
        self.nCities = len(points)
        self.cities = list(range(self.nCities))
        
        #compute distance matrix, assume Euclidian TSP
        self.distMatrix = np.zeros((self.nCities,self.nCities)) #init as nxn matrix
        for i in range(self.nCities):
            for j in range(i+1,self.nCities):
                distItoJ = Point2D.getDistance(points[i], points[j])
                self.distMatrix[i,j] = distItoJ
                self.distMatrix[j,i] = distItoJ 
        
        print("Finished computing distance matrix")

    def getTour_NN(self,start):
        """
        Performs the nearest neighbour algorithm

        Parameters
        ----------
        start : int
            starting point of the tour

        Returns
        -------
        tour : list of ints
            order in which the cities are visitied.

        """
        
        tour = [start]
        notInTour = self.cities.copy()
        notInTour.remove(start)
    
        #print("Start computing NN tour")
        for i in range(self.nCities-1):
            curCity = tour[i]
            closestDist = -1 #initialize with -1
            closestCity = None #initialize with None

            #find closest city not yet in tour
            for j in notInTour:
                dist = self.distMatrix[curCity][j]
                if dist<closestDist or closestCity is None:
                    #update the closest city and distance
                    closestDist = dist
                    closestCity = j
            
            tour.append(closestCity)
            notInTour.remove(closestCity)
        
        #print("Finished computing NN tour")
        

        return tour

    def getTour_NN_RandomStart(self,TimeLimit):
        """
        Performs the nearest neighbour algorithm with random starting points
        
        Parameters
        ----------
        TimeLimit : int
            time limit in seconds
            
        Returns
        -------
        best_tour : list of ints
            order in which the cities are visitied.
        """
        
        file_processing_start_time = time.perf_counter()
        
        randomstart = random.sample(self.cities,  len(self.cities))

        best_tour = self.getTour_NN(randomstart[0])

        first_cost = self.computeCosts(self.getTour_NN(randomstart[0]))
        
        for i in randomstart:
            startPointNN = i
            tour = self.getTour_NN(startPointNN)
           
            if self.computeCosts(tour) < first_cost:
 
                first_cost = self.computeCosts(tour)
                best_tour = tour
 

            
            
            if time.perf_counter() - file_processing_start_time > TimeLimit:  
                print (f"Processing time exceeded time limit seconds for random starting point {startPointNN}. Stopping further calculations.")
                return best_tour, time.perf_counter() - file_processing_start_time
                
        if time.perf_counter() - file_processing_start_time <= TimeLimit:
            print("Processed all starting points within the time limit.")
         
    
        
        total_file_processing_time = time.perf_counter()  - file_processing_start_time
        #print(f"Total file processing time: {total_file_processing_time:.4f} seconds")
        
        
        
        if inst.isFeasible(best_tour) is False:
            print("Error: tour is infeasible after NN with random start")
            return None, None
        
        return best_tour, total_file_processing_time
    
    def plotTour(self, tour, title="TSP Tour"): # This function is AI generated.
        """
        Plots the cities and the tour.
        """
        
        
        # Create a list of x and y coordinates from the points
        x = [p.x for p in self.points]
        y = [p.y for p in self.points]

        plt.figure(figsize=(10, 10))
        plt.scatter(x, y, c='blue', s=50) 


        for i in range(len(tour) - 1):
            start_node = tour[i]
            end_node = tour[i+1]
            plt.plot([self.points[start_node].x, self.points[end_node].x],
                     [self.points[start_node].y, self.points[end_node].y],
                     'r-') 

        
        start_node = tour[-1]
        end_node = tour[0]
        plt.plot([self.points[start_node].x, self.points[end_node].x],
                 [self.points[start_node].y, self.points[end_node].y],
                 'r-')

        start_city = tour[0]
        plt.scatter(self.points[start_city].x, self.points[start_city].y, c='green', s=100, marker='*')

        plt.title(title)
        plt.xlabel("X Coordinate")
        plt.ylabel("Y Coordinate")
        plt.grid(True)
        plt.show()
        plt.savefig(f"1.png", dpi=300, bbox_inches='tight')
        plt.close()
    
    def getCitiesCopy(self): 
        return self.cities.copy()
        
    def evaluateSolution(self,tour):
        if self.isFeasible(tour):
            costs = self.computeCosts(tour)
            print("The solution is feasible with costs "+str(costs))
        else: 
            print("The solution is infeasible")
    
    def isFeasible(self,tour):
        """
        Checks if tour is feasible

        Parameters
        ----------
        tour : list of integers
            order in which cities are visited. For a 4-city TSP, an example tour is [3, 1, 4, 2]

        Returns
        -------
        bool
            TRUE if feasible, FALSE if infeasible.

        """
        #first check if the length of the tour is correct
        if len(tour)!=self.nCities:
            print("Length of tour incorrect")
            return False
        else: 
            #check if all cities in the tour
            for city in self.cities:
                if city not in tour:
                    return False
        return True
    
    def computeCosts(self,tour):
        """
        Computes the costs of a tour

        Parameters
        ----------
        tour : list of integers
            order of cities.

        Returns
        -------
        costs : int
            costs of tour.

        """
        costs = 0
        for i in range(len(tour)-1):
            costs += self.distMatrix[tour[i],tour[i+1]]
            
        # add the costs to complete the tour back to the start
        costs += self.distMatrix[tour[-1],tour[0]]
        return costs
    
    def find_best_insertion_position(self, tour, newcity):
        """
        Finds the best position to insert a new city into the existing tour suck that the increase in costs is minimal.
        
        Parameters
        ----------
        tour : list of integers
            current tour.
        newcity : int
            city to be inserted.
        Returns
        -------
        best_position : int
            position in the tour where the new city should be inserted.
        """
        min_increase = -1
        best_position = -1
        cost = self.computeCosts(tour)
        temptour = tour.copy()
        for i in range(1,len(tour)):
            temptour = tour[:i] + [newcity] + tour[i:]  # This line is AI generated.
            increase = self.computeCosts(temptour) - cost
            if increase < min_increase or best_position == -1:
                    min_increase = increase
                    best_position = i
        return best_position
     

    def getTour_OutlierInsertion(self,timeLimit): 
        
        """
        Performs the outlier insertion heuristic
        
        Parameters
        ----------
        timeLimit : int
            time limit in seconds
        Returns
        
        -------
        tour : list of ints
            order in which the cities are visitied.
        
        """
        
        time_processing_start_time = time.perf_counter()
        startPointNN = 0 
        tour = [startPointNN]
        not_in_tour = self.cities.copy()
        not_in_tour.remove(startPointNN)
        outlier_city = -1
        maxdist = -1
        
        for city in not_in_tour:
            dist = self.distMatrix[startPointNN][city]
            if dist > maxdist:
                maxdist = dist
                outlier_city = city
        
        tour.append(outlier_city)
        not_in_tour.remove(outlier_city)
        
        
        while not_in_tour:
            newcity = -1
            maxdist = -1
            for city_new in not_in_tour:
                tempdist = -1
                for city_in in tour:
                    dist = self.distMatrix[city_new][city_in]
                    if dist > tempdist:
                        tempdist = dist
                if tempdist > maxdist:
                    maxdist = tempdist
                    newcity = city_new

            best_position =  inst.find_best_insertion_position(tour, newcity)
            
            tour.insert(best_position, newcity)
            not_in_tour.remove(newcity)
            
            if time.perf_counter() - time_processing_start_time >  timeLimit:
                tour = tour + not_in_tour
                inst.evaluateSolution(tour)
                print("Time limit exceeded during Outlier insertion.")
                break
        total_processing_time = time.perf_counter() - time_processing_start_time
       
        
        if inst.isFeasible(tour) is False:
            print("Error: tour is infeasible after Outlier insertion")
            return None, None
        
        return tour,total_processing_time
    
    def getTour_GRASPedInsertion(self,timeLimit,rlc):
        
        """
        Performs the GRASP insertion heuristic
        Parameters
        ----------
        timeLimit : int
            time limit in seconds
            rlc : int
            size of the restricted candidate list
        Returns
        -------
            tour : list of ints
                
                order in which the cities are visitied.
        """

        file_processing_start_time = time.perf_counter()
        startPointNN = random.choice(self.cities)
        startPointNN = 0 # remove this line to have random start
        tour = [startPointNN] 
        
        not_in_tour = self.cities.copy()
        not_in_tour.remove(startPointNN)
        outlier_city = -1
        maxdist = -1
        
       
        for city in not_in_tour:
            dist = self.distMatrix[startPointNN][city]
            if dist > maxdist:
                maxdist = dist
                outlier_city = city
        tour.append(outlier_city)
        not_in_tour.remove(outlier_city)
        
       
        while not_in_tour:
            furthest_cities = []
            distances = []
            for city_new in not_in_tour:
                tempdist = -1
                for city_in in tour:
                    dist = self.distMatrix[city_new][city_in]
                    if dist > tempdist:
                        tempdist = dist
                distances.append((tempdist, city_new))
            distances.sort(reverse=True)
            furthest_cities = [city for _, city in distances[:rlc]] # This line is AI generated. I was using for loop to do it.
            newcity = random.choice(furthest_cities)
            
            
            best_position = inst.find_best_insertion_position(tour, newcity) 
            tour.insert(best_position, newcity)
            not_in_tour.remove(newcity)
            
            if time.perf_counter() - file_processing_start_time >  timeLimit:
                tour = tour + not_in_tour
                print("Time limit exceeded during GRASP insertion.")
                if inst.isFeasible(tour) is False:
                    print("Error: tour is infeasible after GRASP insertion")
                    return None, None
                return tour, time.perf_counter() - file_processing_start_time
        file_processing_end_time = time.perf_counter() 
        total_file_processing_time = file_processing_end_time - file_processing_start_time
        #print(f"Total file processing time: {total_file_processing_time:.4f} seconds")
        
        if inst.isFeasible(tour) is False:
            print("Error: tour is infeasible after GRASP insertion")
            return None, None
        
        return tour,total_file_processing_time
   
    def isTwoOpt(self,tour):
        """
        Checks if a tour is 2-optimal
        
        Parameters
        ----------
        tour : list of integers
            order in which cities are visited.
        Returns
        -------
            bool
                TRUE if 2-optimal, FALSE otherwise."""
        n = len(tour)
        for i in range(len(tour) - 1):
            for j in range(i+2, len(tour)):
                
                # At first I did not put %n for j+1, and I had faced issues, %n is suggested by AI,
                # without %n I had index out of range error
                current_edge_cost = self.distMatrix[tour[i], tour[i+1]] + self.distMatrix[tour[j], tour[(j+1)%n]] 
                new_edge_cost = self.distMatrix[tour[i], tour[j]] + self.distMatrix[tour[i+1], tour[(j+1)%n]]
                
                if new_edge_cost < current_edge_cost:
                    return False
        return True

    def makeTwoOpt(self,tour,TimeLimit):
        """
        Performs the 2-opt local search algorithm
        Parameters
        ----------
        tour : list of integers
            order in which cities are visited.
        TimeLimit : int
            time limit in seconds
        Returns 
        -------
            tour : list of integers
                improved tour.
            total_file_processing_time : float
                time taken to perform 2-opt in seconds.
        """

        n = len(tour)
        better = True
        file_processing_start_time = time.perf_counter()
        # Here I first used isTwoOpt function to check if the tour is  2-optimal
        # Since I was checking it in every iteration.
        
        
        while better:
            better = False
            for i in range(len(tour) - 1):  # I could have use it the isTwoOpt function here. I forgot it. :)
                for j in range(i + 2, len(tour)):
                   
                    current_cost = self.distMatrix[tour[i], tour[i+1]] + self.distMatrix[tour[j], tour[(j+1)%n]]
                    new_cost = self.distMatrix[tour[i], tour[j]] + self.distMatrix[tour[i+1], tour[(j+1)%n]]
                    if new_cost < current_cost:
                        tour[i+1:j+1] = tour[j:i:-1] # this line is AI generated.
                        better = True
                        break
                if better:
                    break
                if time.perf_counter() - file_processing_start_time >  TimeLimit:
                    print("Time limit exceeded during 2-opt optimization.")
                    total_file_processing_time = time.perf_counter() - file_processing_start_time
                    if inst.isFeasible(tour) is False:
                        print("Error: tour is infeasible after 2-opt")
                        return None, None
                    return tour,total_file_processing_time
        
        total_file_processing_time = time.perf_counter() - file_processing_start_time
        
        if inst.isFeasible(tour) is False:
            print("Error: tour is infeasible after 2-opt")
            return None, None
        
        return tour, total_file_processing_time
    
    
    def maketwoOptWithCandidateList(self,tour,TimeLimit,rlc):
        
        """
        Performs the 2-opt local search algorithm with candidate list optimization
        Parameters
        ----------
        tour : list of integers
            order in which cities are visited.
        TimeLimit : int
            time limit in seconds
        rlc : int  
            size of the restricted candidate list
        Returns
        -------
        tour : list of integers
            improved tour.
            total_file_processing_time : float
            time taken to perform 2-opt in seconds.
        """
        
        # The idea is https://dm865.github.io/assets/dm865-tsp-ls-handout.pdf.
        
        neighbors = []
        n = len(tour)
        for i in range(len(tour)):
            distances = []
            for j in range(len(tour)):
                if i != j:
                    dist = self.distMatrix[i][j]
                    distances.append((dist, j)) 
            distances.sort()
        
            city_i_neighbors = [city_index for dist, city_index in distances[:rlc]] # This line is AI generated.
         # Store the 10 nearest neighbors for each city
            neighbors.append(city_i_neighbors)
            
        better = True
        file_processing_start_time = time.perf_counter()
        
        while better:
            if time.perf_counter() - file_processing_start_time >  TimeLimit:
                print("Time limit exceeded during 2-opt with candidate list optimization.")
                    #total_file_processing_time = time.perf_counter() - file_processing_start_time
                if inst.isFeasible(tour) is False:
                    print("Error: tour is infeasible after 2-opt with candidate list")
                    return None, None
                return tour, time.perf_counter() - file_processing_start_time
                
                

            # I had problems implanting this part, I used AI for this loop.
            better = False
            for i in range(n):
                for j in neighbors[tour[i]]: # This is not a good way to search, the better way is to use mapping of city to index
                    j_index = -1
                    for k in range(n):
                        if tour[k] == j:
                            j_index = k
                            break
                    if j_index == -1:
                        continue
                    
                    if abs(i - j_index) <= 1:
                        continue
                    
                    inode, jnode = min(i, j_index), max(i, j_index)
                    
                    currentCost = self.distMatrix[tour[inode], tour[(inode + 1)]] + self.distMatrix[tour[jnode], tour[(jnode + 1) % n]]
                    newCost = self.distMatrix[tour[inode], tour[jnode]] + self.distMatrix[tour[(inode + 1)], tour[(jnode + 1) % n]]
                    # it is AI till here.
                    if newCost < currentCost:
                        tour[inode+1:jnode+1] = tour[jnode:inode:-1]
                        better = True
                        break
        
                if better:
                    break

        if inst.isFeasible(tour) is False:
            print("Error: tour is infeasible after 2-opt with candidate list")
            return None, None
            
        
        return tour, time.perf_counter() - file_processing_start_time
    
    
    
   
    def GraspedTwooptCombined(self,timeLimit):
        costbefore = []
        costafter = []
        
        file_processing_start_time = time.perf_counter()
        
        for i in range(200):
            tour = self.getTour_GRASPedInsertion(60,5)[0]
            temp = tour.copy()
            costbefore.append(self.computeCosts(tour))
            if len(tour) < 100:
                improved_tour = self.makeTwoOpt(temp,60)[0]
                costafter.append(self.computeCosts(improved_tour))
            else:
                improved_tour = self.maketwoOptWithCandidateList(temp,60,10)[0]
                costafter.append(self.computeCosts(improved_tour))
            if time.perf_counter() - file_processing_start_time > timeLimit:
                print("Time limit exceeded during GRASPed 2-opt combined optimization.")
                break
            
            #self.evaluateSolution(improved_tour)
        return costbefore,costafter

    def plot_cost_comparison(self,name,costbefore,costafter):
        # Ussed AI to make beutiful, I only had simple satter plot myself..
        plt.style.use('seaborn-v0_8-whitegrid') 
        fig, ax = plt.subplots(figsize=(8, 6))

    
        ax.scatter(costbefore, costafter, facecolors='none', edgecolors='tab:blue', s=100, label='Tours')


        min_val = min(min(costbefore), min(costafter))
        max_val = max(max(costbefore), max(costafter))
    
        
        ax.set_xlim(min_val * 0.95, max_val * 1.05)
        ax.set_ylim(min_val * 0.95, max_val * 1.05)
        
        ax.set_title('Objective Values: Constructive vs. Local Search', fontsize=16)
        ax.set_xlabel('Constructive heuristic', fontsize=12)
        ax.set_ylabel('After local search', fontsize=12)

        
        ax.ticklabel_format(style='sci', axis='both', scilimits=(0,0))

        plt.legend()
        # Display the plot
        plt.savefig(f"{name}.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        return None




  
# I am going to use this cities for testing, I have selected them randomly 
# LargeCitisSelected = 'u1060.tsp', 'u1817.tsp'
# MediumsCitisSelected = 'ali535.tsp', 'gr229.tsp', 'pr299.tsp'
# SmallCitisSelected = ''kroC100.tsp', 'kroB100.tsp', 'ulysses16.tsp', 'ulysses22.tsp', 'kroA100.tsp'
SmallCitisSelected = 'kroC100.tsp', 'kroB100.tsp', 'ulysses16.tsp', 'ulysses22.tsp', 'kroA100.tsp'
MediumsCitisSelected = 'ali535.tsp', 'gr229.tsp', 'pr299.tsp'
LargeCitisSelected = 'u1817.tsp','u1060.tsp'
Cities = SmallCitisSelected + MediumsCitisSelected + LargeCitisSelected
Cities = 'u1817.tsp', 'ali535.tsp' ,'kroB100.tsp'

all = []
results = {}


#For the final tabel.
for city in Cities:
    inst = TSP(city)
    tourNN = inst.getTour_NN(0)
    print("Finished NN")
    
    timeLimit = 60
    
    tourRandom, tourRandomTime = inst.getTour_NN_RandomStart(timeLimit)


    print("Finished Random Start")
    
    tourOutlier,tourOutlierTime= inst.getTour_OutlierInsertion(timeLimit)

    print("Finished Outlier Insertion")
    
    tourgrasp,tourgraspTime = inst.getTour_GRASPedInsertion(timeLimit,5)
    print("Finished GRASP Insertion")
    
    tourtwoopt = tourNN.copy()
    tourtwoopt,tourtwooptTime = inst.makeTwoOpt(tourtwoopt,timeLimit)
    

    #inst.plotTour(tourtwoopt, title=f"TSP Tour after 2-opt for {city}")
    print("Finished 2-Opt")

    touroptlist = tourNN.copy()
    touroptlist,timeRund =  inst.maketwoOptWithCandidateList(touroptlist,timeLimit,10)
    inst.plotTour(touroptlist, title=f"TSP Tour after 2-opt with candidate list for {city}")
    
    costbefore,costafter = inst.GraspedTwooptCombined(500)
  
    inst.plot_cost_comparison(city,costbefore,costafter)
    
    results = {"City": city, "Number of cities" : inst.nCities ,"NN": inst.computeCosts(tourNN), "RandomStart": inst.computeCosts(tourRandom), "RandomStart Time": tourRandomTime,
                "OutlierInsertion": inst.computeCosts(tourOutlier),"OutlierInsertion Time" : tourOutlierTime , "GRASP": inst.computeCosts(tourgrasp), "GRASP time": tourgraspTime,
                "2-Opt": inst.computeCosts(tourtwoopt),"2-Opt time" : tourtwooptTime, "Is 2-Opt after":inst.isTwoOpt(tourtwoopt),"2-opt candidate list" :inst.computeCosts(touroptlist),
                "2-opt candidate list time": timeRund, "Is 2-Opt after candidate list": inst.isTwoOpt(touroptlist)} 
    
    
    all.append(results)
    
    



#print(all)
df = pd.DataFrame(all)
df.to_csv("TSP_Results.csv", index=False)


#I have run these tests separately and saved the results in csv files.
#To test Time limit
costs = {}
temp = []
for timeLimit in [10,30,60,120]:
    for city in Cities:
        inst = TSP(city)
        tourRandom, tourRandomTime = inst.getTour_NN_RandomStart(timeLimit)
        tourcost = inst.computeCosts(tourRandom)
        costs = {"City": city, "Number of cities" : inst.nCities ,"Time limit": timeLimit, "RandomStart Cost": tourcost, "RandomStart Time": tourRandomTime}
        temp.append(costs)
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_TimeLimit_Results.csv", index=False)

costs = {}
temp = []

for timeLimit in [10,30,60,120,500]:
    for city in Cities:
        inst = TSP(city)
        tourOutlier,tourOutlierTime= inst.getTour_OutlierInsertion(timeLimit)
        tourcost = inst.computeCosts(tourOutlier)
        costs = {"City": city, "Number of cities" : inst.nCities ,"Time limit": timeLimit, "OutlierInsertion Cost": tourcost, "OutlierInsertion Time" : tourOutlierTime}
        temp.append(costs)
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_TimeLimit_Outlier_Results_Highertime.csv", index=False)


costs = {}
temp = []
for timeLimit in [10,30,60,120]:
    for city in Cities:
        inst = TSP(city)
        tourgrasp,tourgraspTime = inst.getTour_GRASPedInsertion(timeLimit,5)
        tourcost = inst.computeCosts(tourgrasp)
        costs = {"City": city, "Number of cities" : inst.nCities ,"Time limit": timeLimit, "GRASP Cost": tourcost, "GRASP time": tourgraspTime}
        temp.append(costs)
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_TimeLimit_GRASP_Results_RLC5.csv", index=False)

costs = {}
temp = []

for timeLimit in [10,30,60,120]:
    for city in Cities:
        inst = TSP(city)
        tourNN = inst.getTour_NN(0)
        tourtwoopt = tourNN.copy()
        tourtwoopt,tourtwooptTime = inst.makeTwoOpt(tourtwoopt,timeLimit)
        tourcost = inst.computeCosts(tourtwoopt)
        costs = {"City": city, "Number of cities" : inst.nCities ,"Time limit": timeLimit, "2-Opt Cost": tourcost, "2-Opt time" : tourtwooptTime}
        temp.append(costs)

df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_TimeLimit_2Opt_Results.csv", index=False)

costs = {}
temp = []

for timeLimit in [10,30,60,120]:
    for city in Cities:
        inst = TSP(city)
        tourNN = inst.getTour_NN(0)
        touroptlist = tourNN.copy()
        touroptlist,timeRund =  inst.maketwoOptWithCandidateList(touroptlist,timeLimit,5)
        tourcost = inst.computeCosts(touroptlist)
        costs = {"City": city, "Number of cities" : inst.nCities ,"Time limit": timeLimit, "2-Opt Candidate List Cost": tourcost, "2-Opt Candidate List time" : timeRund}
        temp.append(costs)
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_TimeLimit_2Opt_CandidateList_Results.csv", index=False)

costs = {}
temp = []

# To test RLC for GRASP 

for rlc in [1,3,5,10]:
    for city in Cities:
        inst = TSP(city)
        tourgrasp,tourgraspTime = inst.getTour_GRASPedInsertion(120,rlc)
        tourcost = inst.computeCosts(tourgrasp)
        costs = {"City": city, "Number of cities" : inst.nCities ,"RLC": rlc, "GRASP Cost": tourcost, "GRASP time": tourgraspTime}
        temp.append(costs)
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_RLC_GRASP_Results_highertime.csv", index=False)


# To test RLC for 2-opt with candidate list

costs = {}
temp = []

for rlc in [1,3,5,10]:
    for city in Cities:
        inst = TSP(city)
        tourNN = inst.getTour_NN(0)
        touroptlist = tourNN.copy()
        touroptlist,timeRund =  inst.maketwoOptWithCandidateList(touroptlist,30,rlc)
        tourcost = inst.computeCosts(touroptlist)
        costs = {"City": city, "Number of cities" : inst.nCities ,"RLC": rlc, "2-Opt Candidate List Cost": tourcost, "2-Opt Candidate List time" : timeRund}
        temp.append(costs)
        
df_time = pd.DataFrame(temp)
df_time.to_csv("TSP_RLC_2Opt_CandidateList_Results.csv", index=False)


