import matplotlib.pyplot as plt
import numpy as np
import random

with open("image.txt", "r") as f:
    data = f.read()

# Remove brackets and whitespace, then split by comma
data = data.replace('[', '').replace(']', '')

# Convert to integers
l = [int(x.strip()) for x in data.split(',')]

x=[]
for i in range(len(l)//512):
    p = []
    for j in range(512):
        p.append(l[i*512 + j])
    x.append(p)
print(x)
x=np.fliplr(x)


# Suppose pixels is a flat list of 512*512 grayscale values
pixels_array = np.array(x).reshape((512, 512))

block_size = 128
blocks = []

# Divide image into 16 blocks
for i in range(0, 512, block_size):
    for j in range(0, 512, block_size):
        block = pixels_array[i:i+block_size, j:j+block_size].copy()
        blocks.append(block)

def energy2(blocks):
    total1 = 0
    total2 = 0
    # Compare horizontal neighbors
    for i in range(0, 4):
        for j in range(3):
            left = blocks[i*4 + j]
            right = blocks[i*4 + j + 1]
            total1 += np.sum(np.abs(left[:, -1] - right[:, 0]))

    # Compare vertical neighbors
    for i in range(3):
        for j in range(4):
            top = blocks[i*4 + j]
            bottom = blocks[(i+1)*4 + j]
            total2 += np.sum(np.abs(top[-1, :] - bottom[0, :]))
            
    return (total1 + total2)/2



def simulated_annealing(blocks, T=1250, alpha=0.998, iterations=5000):
    current_blocks = blocks.copy()
    current_energy = energy2(current_blocks)
    
    for it in range(iterations):
        # Pick two random blocks to swap
        a, b = random.sample(range(16), 2)
        new_blocks = current_blocks.copy()
        new_blocks[a], new_blocks[b] = new_blocks[b], new_blocks[a]
        
        new_energy = energy2(new_blocks)
        delta = new_energy - current_energy
        
        # Accept with probability
        if delta < 0 or random.random() < np.exp(-delta / T):
            current_blocks = new_blocks
            current_energy = new_energy
        
        # Cool down
        T *= alpha
        
    return current_blocks

flipped_blocks = simulated_annealing(blocks)

# Rebuild the 512x512 image
new_image = np.zeros((512, 512), dtype=np.uint8)

for i in range(4):
    for j in range(4):
        new_image[i*128:(i+1)*128, j*128:(j+1)*128] = flipped_blocks[i*4 + j]

import matplotlib.pyplot as plt

plt.imshow(new_image, cmap='gray')  # grayscale image
plt.axis('off')  # hide axes
plt.show()
