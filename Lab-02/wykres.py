import matplotlib.pyplot as plt

trudnosc = [1, 2, 3, 4, 5, 6]
teoria = [16, 256, 4096, 65536, 1048576, 16777216]
nonce = [11.20, 686.20, 5755.20, 38427.00, 1103687.80, 9616341.00]

plt.plot(trudnosc, teoria, marker="o", label="Teoretyczna liczba prób")
plt.plot(trudnosc, [n + 1 for n in nonce], marker="s",
         label="Zmierzona liczba prób")

plt.yscale("log")
plt.xlabel("Trudność")
plt.ylabel("Liczba prób")
plt.title("Wpływ trudności na wydobywanie bloków")
plt.legend()
plt.grid(True)
plt.savefig("wykres_trudnosc.png")
plt.show()