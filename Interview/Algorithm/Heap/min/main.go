package main

import "fmt"

type heap []int

func (h heap) parent(i int) int {
	return (i - 1) / 2
}

func (h heap) leftChild(i int) int {
	return 2*i + 1
}

func (h heap) rightChild(i int) int {
	return 2*i + 2
}

func (h heap) swap(i, j int) {
	h[i], h[j] = h[j], h[i]
}

func (h heap) heapifyUp(i int) {
	for i > 0 && h[i] < h[h.parent(i)] {
		h.swap(i, h.parent(i))
		i = h.parent(i)
	}
}

func (h *heap) insert(value int) {
	*h = append(*h, value)
	h.heapifyUp(len(*h) - 1)
}

func (h *heap) extractMin() {

}

func (h *heap) peek() {

}

func (h *heap) decreaseKey() {

}

func main() {
	// h := &heap{}
	// h.insert(4)
	// h.insert(2)
	// h.insert(5)
	// h.insert(1)
	// h.insert(3)
	// fmt.Println(h)

	nums := []int{-1, 2, 2}
	fmt.Println(sortedSquares(nums))
}

func sortedSquares(nums []int) []int {
	minPosIdx := len(nums) - 1
	for i := 0; i < len(nums)-1; i++ {
		if nums[i] >= 0 {
			minPosIdx = i
			break
		}
	}

	fmt.Println(minPosIdx)

	result := make([]int, len(nums))
	result[0] = nums[minPosIdx] * nums[minPosIdx]
	resultIdx := 0 // increase before using

	left, right := minPosIdx-1, minPosIdx+1
	for left >= 0 || right < len(nums) {
		resultIdx++
		if left < 0 {
			result[resultIdx] = nums[right] * nums[right]
			right++
			continue
		}
		if right > len(nums)-1 {
			result[resultIdx] = nums[left] * nums[left]
			left--
			continue
		}
		if nums[left]*-1 < nums[right] {
			result[resultIdx] = nums[left] * nums[left]
			left--
		} else {
			result[resultIdx] = nums[right] * nums[right]
			right++
		}
	}

	return result
}
