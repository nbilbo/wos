# default.
from typing import Dict
from typing import List
from typing import Tuple


class Meter(object):
    """Aggregates damage, healing, and received damage by player.
    """
    PLAYER_ID_MIN = 0x00000100

    def __init__(self) -> None:
        """Initializes the combat meter.

        Creates dictionaries to store accumulated combat statistics
        and the ownership relationships between spawned entities
        and their owners.

        Attributes:
            damage_owners: Maps entity IDs to accumulated damage dealt.
            healing_owners: Maps player IDs to accumulated healing.
            received_owners: Maps entity IDs to accumulated damage received.
            spawn_owners: Maps spawned entity IDs to their owner IDs.
        """
        self.damage_owners = {}
        self.healing_owners = {}
        self.received_owners = {}
        self.spawn_owners = {}

    def is_player(self, entity_id: int) -> bool:
        """Checks whether an entity ID matches the player ID format.

        A valid player ID must have its highest byte set to zero
        and must be greater than or equal to PLAYER_ID_MIN.

        Args:
            entity_id: Entity identifier to validate.

        Returns:
            True if the entity ID matches the player ID criteria.
            False otherwise.
        """
        return (entity_id >> 24) == 0 and entity_id >= self.PLAYER_ID_MIN

    def clear_damage_owners(self) -> None:
        """Clears all accumulated damage statistics.
        """
        self.damage_owners.clear()

    def clear_healing_owners(self) -> None:
        """Clears all accumulated healing statistics.
        """
        self.healing_owners.clear()

    def clear_received_owners(self) -> None:
        """Clears all accumulated received damage statistics.
        """
        self.received_owners.clear()

    def get_players_damage(self, reverse: bool = True) -> List[Tuple[int, int]]:
        """Returns accumulated damage dealt by players.

        Creates a snapshot of the damage statistics, filters out
        creatures and summons, and sorts the remaining players
        by their accumulated damage.

        Damage dealt by summons is attributed to their owners
        during register_damage().

        Args:
            reverse: If True, sorts damage in descending order.
                If False, sorts damage in ascending order.

        Returns:
            A list of tuples containing:
                - Player ID.
                - Accumulated damage amount.
        """
        snapshot = dict(self.damage_owners)

        players = {entity_id: damage for entity_id, damage in snapshot.items() if self.is_player(entity_id)}

        return sorted(players.items(), key=lambda item: item[1], reverse=reverse)

    def get_players_healing(self, reverse: bool = True) -> List[Tuple[int, int]]:
        """Returns accumulated healing performed by players.

        Filters out entities that do not match the player ID format
        and sorts the remaining players by their healing amount.

        Args:
            reverse: If True, sorts healing in descending order.
                If False, sorts healing in ascending order.

        Returns:
            A list of tuples containing:
                - Player ID.
                - Accumulated healing amount.
        """
        snapshot = dict(self.healing_owners)

        players = {entity_id: healing for entity_id, healing in snapshot.items() if self.is_player(entity_id)}

        return sorted(players.items(), key=lambda item: item[1], reverse=reverse)
    
    def get_players_received(self, reverse: bool = True) -> List[Tuple[int, int]]:
        """Returns accumulated damage received by players.

        Filters out entities that do not match the player ID format
        and sorts the remaining players by their received damage.

        Args:
            reverse: If True, sorts received damage in descending order.
                If False, sorts received damage in ascending order.

        Returns:
            A list of tuples containing:
                - Player ID.
                - Accumulated damage received.
        """
        snapshot = dict(self.received_owners)

        players = {entity_id: received for entity_id, received in snapshot.items() if self.is_player(entity_id)}

        return sorted(players.items(), key=lambda item: item[1], reverse=reverse)

    def register_damage(self, damage: Tuple[int, int, int]) -> None:
        """Registers damage and attributes summon damage to its owner.

        If the attacker is a spawned entity, its damage is attributed
        to the corresponding owner. Otherwise, the damage is attributed
        directly to the attacker.

        Args:
            damage: Tuple containing:
                - Damage amount.
                - Attacker entity ID.
                - Target entity ID.
        """
        amount, attacker, target = damage
        spawn = self.spawn_owners.get(attacker, attacker)
        self.damage_owners[spawn] = self.damage_owners.get(spawn, 0) + amount

    def register_healing(self, healing: Tuple[int, int, int, bool]) -> None:
        """Registers healing performed by a player.

        Accumulates the healing amount using the source player ID.

        Args:
            healing: Tuple containing:
                - Healing amount.
                - Target entity ID.
                - Source player ID.
                - Critical healing flag.
        """
        amount, target, source, crit = healing

        self.healing_owners[source] = self.healing_owners.get(source, 0) + amount

    def register_spawn(self, spawn: Tuple[int, int, int]) -> None:
        """Registers the ownership relationship of a spawned entity.

        Stores the owner ID associated with a spawned entity.
        This relationship is later used to attribute summon damage
        to the corresponding owner.

        Args:
            spawn: Tuple containing:
                - Spawn type ID.
                - Spawned entity ID.
                - Owner entity ID.
        """
        type_id, entity_id, owner_id = spawn
        self.spawn_owners[entity_id] = owner_id

    def register_received(self, received: Tuple[int, int, int]) -> None:
        """Registers damage received by an entity.

        Accumulates the received damage using the target entity ID.

        Args:
            received: Tuple containing:
                - Damage amount.
                - Attacker entity ID.
                - Target entity ID.
        """
        amount, attacker, target = received 
        self.received_owners[target] = self.received_owners.get(target, 0) + amount

