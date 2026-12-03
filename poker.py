# Five-card draw: player and dealer each get one chance to replace cards.
# Cards are (numeric rank, suit) tuples; ranks 2-14 run from two through ace.
# A Jack is represented by 11, Queen by 12, King by 13, and Ace by 14.


# IMPORTS
import random 
from collections import Counter

import screen
from betting import get_bet
# =============================================================
# Unlike Blackjack's string ranks, numeric ranks allow direct strength comparisons.
RANKS = {11: "J", 12: "Q", 13: "K", 14: "A"} 
SUITS = ("♣", "♦", "♥", "♠")

# ================== DECK AND HAND MANAGEMENT FUNCTIONS ================== 
def create_deck():
    # Build all 52 rank/suit combinations; the round shuffles this list later.
    return [(rank, suit) for rank in range(2, 15) for suit in SUITS]


def deal_hand(deck):
    # Remove five cards from the end of the shared deck so they cannot be dealt again.
    return [deck.pop() for _ in range(5)]


def describe_card(card):
    # Dictionary get() supplies a face-card label, or keeps the number as its default.
    rank, suit = card
    return f"{RANKS.get(rank, rank)}{suit}"


def describe_hand(hand):
    # enumerate(..., 1) labels cards 1-5 to match the player's discard choices.
    return " ".join(f"{index}. {describe_card(card)}" for index, card in enumerate(hand, 1))

# ================== HAND RANKING FUNCTIONS ================== 

    # This function ranks the strength of a hand for comparison purposes. and handles different cases of hand combinations for poker hands.
    # i.e royal flush, straight flush, four of a kind, full house, flush, straight, etc
    # the function returns a tuple where the first element is the category and the subsequent elements are card ranks used to break ties
def rank_hand(hand):
    # Return (category, tie-breakers...) for a five-card hand. Higher tuples win:
    # Python compares their elements left to right until it finds a difference.
    # Categories: 0 high card, 1 pair, 2 two pair, 3 trips, 4 straight, 5 flush,
    # 6 full house, 7 four of a kind, 8 straight flush (including a royal flush).
    ranks = [rank for rank, _ in hand]
    # Counter counts occurrences of each rank; sorting (count, rank) descending
    # puts larger matching groups first, then higher ranks within equal-size groups.
    
    
    counts = Counter(ranks) # counts is the varialble holding the frequency of each rank
    # it uses the Counter method to tally how many times each rank appears in the hand.
    
    groups = sorted(((count, rank) for rank, count in counts.items()), reverse=True) # groups is the variable that lists (count, rank) pairs, largest groups first.
    # it uses the sorted method for the (count, rank) pairs to order them by count first, then rank.
    # Count in counts.items() is used to create the (count, rank) pairs for sorting
    # Reverse + True ensures the largest counts and ranks come first.
    
    # distict is the sorted list of unique ranks in the hand.
    # it works by using the sorted() function on the COUNTS VARIABLE 
    # this variable is used to determine if the hand forms a straight.
    distinct = sorted(counts)  # Sorted dictionary keys give the unique ranks.
    
    straight_high = 0 # The highest card in a straight, 0 if no straight is present.
    
    # ======================= DETERMING DIFFERENT HAND CATEGORIES AND VALUE=======================
    
    # Check for a straight by examining the distinct ranks.
    # if the number of distinct ranks is 5, it could be a straight.
    if len(distinct) == 5:
        # THIS CHECKS FOR THE SPECIAL CASE OF A FIVE-HIGH STRAIGHT (A-2-3-4-5)
        if distinct == [2, 3, 4, 5, 14]:
            # Set the straight high to 5 for the five-high straight. THE ACE IS TREATED AS ONE IN THIS CASE ONLY
            straight_high = 5
            
        # Check for a regular straight by ensuring the highest and lowest cards differ by 4 in the distinct ranks list.
        elif distinct[-1] - distinct[0] == 4:
            # Five unique ranks spanning four steps must be consecutive.
            straight_high = distinct[-1]

    # Check for a flush by examining if all suits in the hand are the same.
    # the flush variable is assigned as a 1 if all suits are the same, otherwise 0.
    # suit for _ is a compact loop that cycles through all cards in and unpacks the assigned tuple for each card to extract the suit
    # RECALL that each card is represented as a tuple (rank, suit).
    # If the cards are consecutive and share the same
    # suit then is a straight flush.
    flush = len({suit for _, suit in hand}) == 1  # A set removes duplicate suits.
    # Check strongest categories first because a hand may satisfy weaker ones too.
    if straight_high and flush: # if the hand is both a straight and a flush, it's a straight flush.
        return (8, straight_high) # therefore return the straight flush category number and straight high number as the tuple to store
    
    # Check for four of a kind (quads) by examining the first group in the sorted groups list.
    # the groups variable is a list of tuples (count, rank) sorted by count descending, then rank descending.
    # groups[0][0] is the first ELEMENT of the first tuple in the sorted groups list. i.e the 2 in a (2,3) tuple.
    # groups[0][1] is the rank associated with that count. i.e the 3 in a (2,3) tuple.
    # Therefore, groups[0][0] == 4 checks if there are four cards of the same rank in the player's hand.
    if groups[0][0] == 4:
        quad = groups[0][1]
        # next() selects the lone unmatched rank to break ties between equal four of a kind hands between player and dealer
        return (7, quad, next(rank for rank in ranks if rank != quad))
    # Check for a full house by examining if the first group is three of a kind and the second group is a pair.
    if groups[0][0] == 3 and groups[1][0] == 2:
        return (6, groups[0][1], groups[1][1]) # assign the hand its appropriate category and relevant ranks for comparison. to dealer's hand
    
    # this statement handles a flush by checking if all cards share the same suit.
    if flush:
        # * just adds another element to an existing tuple.
        # i.e if the sorted ranks are [14, 13, 11, 9, 7], the tuple will be (5, 14, 13, 11, 9, 7) for tie-breaking.
        return (5, *sorted(ranks, reverse=True))
    
    # this statment handles a straight by checking if the hand has consecutive ranks. and assigns the appropriate category and high card 
    if straight_high:
        return (4, straight_high)
    
    # this staatementhandles three of a kind by checking if the first group has a count of 3. Kickers are used for tie-breaking.
    if groups[0][0] == 3:
        trip = groups[0][1]
        # Kickers are unmatched cards, compared highest first when groups tie.
        kickers = sorted((rank for rank in ranks if rank != trip), reverse=True)
        return (3, trip, *kickers)
    
    # this if statement handles two pair by checking if the first two groups have a count of 2. The remaining card is used as a kicker.
    if groups[0][0] == 2 and groups[1][0] == 2:
        # Compare the higher pair, then the lower pair, then the remaining card.
        pairs = sorted((rank for count, rank in groups if count == 2), reverse=True)
        kicker = next(rank for rank in ranks if rank not in pairs)
        return (2, *pairs, kicker)
    # this statement handles handles the two weakest poker hand categories: one pair and high card.
    if groups[0][0] == 2: # checks for a pair
        pair = groups[0][1] # the rank of the pair.
        kickers = sorted((rank for rank in ranks if rank != pair), reverse=True) # the remaining cards used for tie-breaking so we sort the leftovers by descending rank.
        return (1, pair, *kickers) # return the hand category, the pair, and the leftover cardss
    return (0, *sorted(ranks, reverse=True)) # otherwise the hand is the worst possible category: high card.

# Returns the readable name of a hand category
def hand_name(hand):
    # The category number is also the index of its readable name below.
    return (
        "high card",
        "one pair",
        "two pair",
        "three of a kind",
        "straight",
        "flush",
        "full house",
        "four of a kind",
        "straight flush",
    )[rank_hand(hand)[0]] # the list after the return has the effect of mapping the category number to its readable name.

# Returns a textual representation of the hand without position numbers.
def cards_text(hand):
    # The hand without position numbers, for the round recap.
    return " ".join(describe_card(card) for card in hand)

# Prompts the player to choose which cards to discard, returning their zero-based positions.
def choose_discards(balance, bet, hand):
    # Read positions 1-5 from the player; return zero-based indexes for list access.
    while True:
        # Redraw the bet and the numbered hand (with its current rank) before each try.
        screen.show(
            "Poker",
            balance,
            [
                f"Bet: {screen.money(bet)}",
                "",
                f"Your hand: {describe_hand(hand)}  ({hand_name(hand)})",
                "",
            ],
            at_table=True,
        )
        choice = input(
            "Discard up to 3 cards by position (comma-separated), or press Enter to stand: "
        ).strip()
        if choice == "":
            # Standing means keeping every card, represented by no discard indexes.
            return []
        parts = [part.strip() for part in choice.split(",")]
        # Require at most three valid positions with no duplicates (e.g. "1,1").
        # The and checks stop at the first failure, before converting invalid text.
        if (
            len(parts) <= 3
            and all(part.isdigit() and 1 <= int(part) <= 5 for part in parts)
            and len({int(part) for part in parts}) == len(parts)
        ):
            return [int(part) - 1 for part in parts]
        # The loop redraws the same hand with this message at the top.
        screen.notice("Invalid choice. Enter up to 3 different positions from 1 to 5.", "error")

# Handles drawing replacement cards for the specified positions in the hand.
def draw_replacements(hand, deck, positions):
    # Copy the hand so the original stays intact; drawing still consumes deck cards.
    updated = list(hand)
    for position in positions:
        updated[position] = deck.pop()
    return updated

# the dealer's discard strategy.
def dealer_discards(hand):
    # Simple strategy: keep a straight or better; otherwise keep all matching ranks.
    counts = Counter(rank for rank, _ in hand)
    if rank_hand(hand)[0] >= 4:
        return []
    matched_ranks = {rank for rank, count in counts.items() if count >= 2}
    if matched_ranks:
        return [index for index, (rank, _) in enumerate(hand) if rank not in matched_ranks]
    # Without matches, sort card indexes by rank and keep the two highest cards.
    # The lambda tells sorted() which rank belongs to each index.
    keep = set(sorted(range(5), key=lambda index: hand[index][0], reverse=True)[:2])
    return [index for index in range(5) if index not in keep]

# Resolves the outcome of a round by comparing the player's and dealer's hands. Returns the balance change.
def resolve(player_hand, dealer_hand, bet):
    # Compare category/tie-breaker tuples; suits never break ties in this game.
    # Return only the balance change because no stake has been deducted yet.
    player_score = rank_hand(player_hand)
    dealer_score = rank_hand(dealer_hand)
    if player_score > dealer_score:
        return bet
    if player_score < dealer_score:
        return -bet
    return 0


def poker(balance):
    # Coordinate one complete round. Cancelling the bet returns None, which tells
    # the garage that the player left the table.
    # The two body lines remind the player of the rules on the bet screen.
    bet = get_bet(
        balance,
        "Poker",
        [
            "Five-Card Draw: discard and draw up to 3 cards, then beat the dealer's hand.",
            "A win pays 1 to 1 and a tie returns your bet.",
        ],
    )
    if bet is None:
        return None

    # Both hands and all replacements use one shuffled deck to avoid duplicate cards.
    deck = create_deck()
    random.shuffle(deck)
    player_hand = deal_hand(deck)
    dealer_hand = deal_hand(deck)
    # The player chooses which cards to swap; the new cards come from the same deck.
    discards = choose_discards(balance, bet, player_hand)
    player_hand = draw_replacements(player_hand, deck, discards)
    # The dealer chooses discards automatically and reveals its hand after drawing.
    dealer_hand = draw_replacements(dealer_hand, deck, dealer_discards(dealer_hand))

    # Name both hands for the recap, then settle the bet.
    # The two names are assigned in one line: yours gets the first, theirs the second.
    yours, theirs = hand_name(player_hand), hand_name(dealer_hand)
    change = resolve(player_hand, dealer_hand, bet)
    # Pick the sentence for the history, plus the kind that sets its color.
    if change > 0:
        outcome, kind = f"Your {yours} beats the dealer's {theirs}. You win ${change}!", "win"
    elif change < 0:
        outcome, kind = f"The dealer's {theirs} beats your {yours}. You lose ${bet}.", "lose"
    else:
        outcome, kind = f"Both have {yours}. Push — your bet is returned.", "push"

    # Save both final hands for the recent-rounds history shown on the next screen.
    screen.record_round(
        "Poker",
        outcome,
        [
            f"You:    {cards_text(player_hand)} ({yours})",
            f"Dealer: {cards_text(dealer_hand)} ({theirs})",
        ],
        kind,
    )
    # A win adds the bet, a loss subtracts it, and a tie adds zero.
    return balance + change
