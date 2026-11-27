package main

import "fmt"

// /*
// 	Desciption:
// 	Complexity:
// 		- Avg:
// 		- Best:
// 		- Worst:
// 	Pros:
// 		-
// 	Cons:
// 		-
// */

func search(array []int, value int) int {
	return _search(array, value, 0, len(array)-1)
}

func _search(array []int, value, left, right int) int {
	if left > right {
		return -1
	}
	mid := (left + right) / 2
	if array[mid] == value {
		return mid
	} else if array[mid] > value {
		return _search(array, value, left, mid-1)
	} else {
		return _search(array, value, mid+1, right)
	}
}

func main() {
	arr := []int{1, 2, 3, 4, 5, 6, 8}
	fmt.Println(search(arr, 5))
}
