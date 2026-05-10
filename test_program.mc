int x;
int y = 5;
float z = 3.14;
int list[10];

x = y + 2;
list[0] = 10;
list[1] = 20;

// if-else
if (x > 4) {
    x = x + 1;
} else {
    x = x - 1;
}

// while loop
int i = 0;
while (i < 5) {
    i = i + 1;
}

// for loop
int sum = 0;
for (int k = 0; k < 3; k = k + 1) {
    sum = sum + k;
}

// relational and arithmetic combined
float result = z * 2;
int flag = x != y;

print(sum);
print(result);
print(x);
