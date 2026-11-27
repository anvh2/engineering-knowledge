package main

import "fmt"

type KthLargest struct {
	heap []int
	kth  int
}

func Constructor(k int, nums []int) KthLargest {
	for i := len(nums) / 2; i >= 0; i-- {
		heapifyDown(nums, i)
	}
	for len(nums) > k {
		removeRoot(&nums)
	}
	return KthLargest{
		heap: nums,
		kth:  k,
	}
}

func (this *KthLargest) Add(val int) int {
	this.heap = append(this.heap, val)
	heapifyUp(this.heap, len(this.heap)-1)
	if len(this.heap) > this.kth {
		removeRoot(&this.heap)
	}
	return this.heap[0]
}

func heapifyUp(nums []int, idx int) {
	parent := (idx - 1) / 2
	for idx >= 0 && nums[idx] < nums[parent] {
		nums[parent], nums[idx] = nums[idx], nums[parent]
		idx, parent = parent, (parent-1)/2
	}
}

func heapifyDown(nums []int, idx int) {
	smallest, left, right := idx, 2*idx+1, 2*idx+2
	if left < len(nums) && nums[left] < nums[smallest] {
		smallest = left
	}
	if right < len(nums) && nums[right] < nums[smallest] {
		smallest = right
	}
	if smallest != idx {
		nums[smallest], nums[idx] = nums[idx], nums[smallest]
		heapifyDown(nums, smallest)
	}
}

func removeRoot(nums *[]int) {
	if len(*nums) == 0 {
		return
	}
	(*nums)[0] = (*nums)[len(*nums)-1]
	*nums = (*nums)[:len(*nums)-1]
	heapifyUp(*nums, 0)
}

func main() {
	nums := []int{4, 5, 8, 2}

	kl := Constructor(3, nums)
	fmt.Println(kl.heap)

	fmt.Println(kl.Add(3), kl.heap)

	fmt.Println(kl.Add(5), kl.heap)
	fmt.Println(kl.Add(10), kl.heap)
	// fmt.Println(kl.Add(9), kl.heap)
	// fmt.Println(kl.Add(4), kl.heap)
}
