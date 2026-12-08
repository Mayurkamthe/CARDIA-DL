"""Inter-patient split (de Chazal et al., 2004): no test patient is seen in training."""
DS1 = ["101", "106", "108", "109", "112", "114", "115", "116", "118", "119", "122",
       "124", "201", "203", "205", "207", "208", "209", "215", "220", "223", "230"]
DS2 = ["100", "103", "105", "111", "113", "117", "121", "123", "200", "202", "210",
       "212", "213", "214", "219", "221", "222", "228", "231", "232", "233", "234"]
VALIDATION = ["114", "207", "223"]          # taken from DS1, used to pick the best epoch
TRAIN = [r for r in DS1 if r not in VALIDATION]
