import time
import random
import math
from BoardClasses import Move
from BoardClasses import Board
from copy import deepcopy
from Checker import Checker

#The following part should be completed by students.
#Students can modify anything except the class name and exisiting functions and varibles.
class StudentAI():
    class MCTS():
        class Node():
            def __init__(self, color, state, move=None, parent=None):
                self.move = move
                self.color = color # color of move that resulted in this state
                self.state = deepcopy(state)
                self.parent = parent
                self.moves = []
                self.children = []
                self.visits = 0
                self.wins = 0
            
            def getBestChild(self):
                """Find the best child node for our current node to expand on"""
                max_utc = float('-inf')
                best_child = self

                for child in self.children: # look at all children
                    if (child.UCT() > max_utc): # compare UCT
                        max_utc = child.UCT()
                        best_child = child
                    elif (child.UCT() == max_utc): # UCT tie breaker using less visits
                        if (child.visits < best_child.visits): 
                            best_child = child
                
                return best_child

            def UCT(self):
                """UCT Algorithm to calculate UCT value when comparing Nodes"""

                constant = math.sqrt(2)
                return (self.wins / self.visits) + (constant * math.sqrt(math.log(self.parent.visits) / self.visits)) # UCT Algorithm

            def isFullyExpanded(self):
                """If no more actions are available then return true because tree is fully expanded"""
        
                return len(self.moves) == 0

        def __init__(self, board, color):
            self.root = self.Node(color=color, state=board, move=None, parent=None) # current board state after getMove(). set Node color to opponent's color
            self.root.moves = [move for piece in self.root.state.get_all_possible_moves(1 if color == 2 else 2) for move in piece]
            self.color = color

        def getBestMove(self):
            """Chooses best move based on children nodes"""
 
            return self.root.getBestChild().move

        def runIterations(self, StudentAI, iterations=1000):
            """Runs MCST iterations"""
            curr_iter = 0
            while(curr_iter < iterations):
                node = self.select(self.root)

                if(not node.isFullyExpanded()):
                    node = self.expand(node)

                sim_result = self.simulate(node)
                self.backprop(node, sim_result)

                curr_iter += 1

        def select(self, node):
            """Selects node to be expanded"""
            while(node.state.is_win("B" if node.color == 2 else "W") == 0 and node.isFullyExpanded()):
                if not node.children:
                    return node
                node = node.getBestChild() # change nodes until curr is game over state or must be expanded

            return node

        def expand(self, node):
            """Expands a node and makes a child node with +1 random move"""
            next_color = 1 if node.color == 2 else 2

            if(len(node.moves) > 0):
                unexplored_child = self.Node(color=next_color, state=node.state, move=node.moves[0], parent=node) # create child Node for unexplored move. set parent to node and color to opposite of parent
                unexplored_child.state.make_move(node.moves[0], next_color) # apply move in unexplored child
                unexplored_child.moves = [move for piece in unexplored_child.state.get_all_possible_moves(node.color) for move in piece]

                node.children.append(unexplored_child) # append unexplored child to parent's children list
                node.moves.pop(0) # remove new node's move from parent node

                return unexplored_child
            
            else:
                return node

        def simulate(self, node):
            """Simulates the expanded node using random moves to get a match result"""

            sim_board = deepcopy(node.state)
            sim_turn = 1 if node.color == 2 else 2

            # simulate game of random moves
            while(True): # make moves until game is over
                all_moves = sim_board.get_all_possible_moves(sim_turn) # get all moves
                if(len(all_moves) == 0):
                    return 1 if sim_turn == 2 else 2
                
                result = sim_board.is_win("B" if sim_turn == 1 else "W")
                if(result != 0):
                    return result
                move = random.choice(random.choice(all_moves)) # select a random move

                sim_board.make_move(move, sim_turn) # apply move
                sim_turn = 1 if sim_turn == 2 else 2 # swap color turns
                
        def backprop(self, node, result):
            """Propogates the simulated game result to the parent nodes"""
            node.visits += 1 # increment visits for current node
            if(result == node.color or (node.color == self.color and result == -1)): # win/tie 
                node.wins += 1

            if(node.parent):
                self.backprop(node.parent, result)

    def __init__(self,col,row,p):
        """Init StudentAI"""
        self.col = col
        self.row = row
        self.p = p
        self.board = Board(col,row,p)
        self.board.initialize_game()
        self.color = ''
        self.opponent = {1:2,2:1}
        self.color = 2

    def get_move(self,move):
        """Get move from opponent (if there is - only for first move) and make and send our AI's move"""
        if len(move) != 0:
            self.board.make_move(move, self.opponent[self.color])

        else:
            self.color = 1
            
        mcts = self.MCTS(self.board, self.opponent[self.color])
        mcts.runIterations(self, 10000)

        move = mcts.getBestMove()
        self.board.make_move(move, self.color)

        return move