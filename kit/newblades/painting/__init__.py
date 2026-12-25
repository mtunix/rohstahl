"""Paints our own textures from scratch. No picture from the games is used.

Every surface is a small function that returns a `Relief`: colours plus a height map, like clay that
has been coloured. `brushes.light` then lights it from the upper left, darkens the grooves and
brightens the edges, which gives the hand-painted look of the original weapons.
"""
