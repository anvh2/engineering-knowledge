package main

import "fmt"

/*
	Desciption:
	Complexity:
		- Avg:
		- Best:
		- Worst:
	Pros:
		-
	Cons:
		-
*/

func sort(array []int, left, right int) {
	if left+1 == right {
		if array[left] > array[right] {
			swap(array, left, right)
		}
		return
	}

	mid := (left + right) / 2
	sort(array, left, mid-1)
	sort(array, mid, right)
}

func swap(arr []int, i, j int) {
	arr[i], arr[j] = arr[j], arr[i]
}

func main() {
	arr := []int{5, 1, 6, 2, 4, 3}
	sort(arr, 0, len(arr)-1)
	fmt.Println(arr)
}
