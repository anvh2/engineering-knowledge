package main

// import "fmt"

// /*
// 	Desciption: Search element from sorted array, devide array size until found the value
// 	Complexity:
// 		- Avg: O(logn)
// 		- Best: 1
// 		- Worst: logn
// 	Pros:
// 		- Simple
// 		- Suitable for big size
// 	Cons:
// 		- Only for sorted array
// */

// func search(array []int, value int) int {
// 	left, right := 0, len(array)-1
// 	for left <= right {
// 		mid := (left + right) / 2
// 		if array[mid] == value {
// 			return mid
// 		} else if array[mid] > value {
// 			right = mid - 1
// 		} else {
// 			left = mid + 1
// 		}
// 	}

// 	return -1
// }

// func main() {
// 	arr := []int{1, 2, 3, 4, 5, 6, 8}
// 	fmt.Println(search(arr, 5))
// }
