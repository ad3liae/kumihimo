import Foundation
import SwiftData
import Testing
@testable import Kumihimo

@MainActor
struct HomeProjectDeletionTests {
    @Test func cancelKeepsProjectInStore() throws {
        let (container, project) = try makeContainerWithProject()
        let state = HomeViewState()

        state.requestDeletion(of: project)
        state.cancelDeletion()

        #expect(try container.mainContext.fetchCount(FetchDescriptor<KumihimoProject>()) == 1)
        #expect(state.projectPendingDeletion == nil)
    }

    @Test func confirmationRemovesProjectFromStore() throws {
        let (container, project) = try makeContainerWithProject()
        let store = HomeProjectStore(context: container.mainContext)
        let state = HomeViewState()

        store.load()
        state.requestDeletion(of: project)
        state.confirmDeletion(using: store)

        #expect(try container.mainContext.fetchCount(FetchDescriptor<KumihimoProject>()) == 0)
        #expect(state.projectPendingDeletion == nil)
        #expect(!state.showsDeletionError)
        #expect(store.projects.isEmpty)
    }

    /// **The list has as many projects as are kept, at every step** (Task 117): while the
    /// alert asks, after it is cancelled, as often as it is, and after it is confirmed, when
    /// the one asked about is gone and no other. What the rows do while the alert is up is
    /// SwiftUI's and is not seen here; it was held against the simulator.
    @Test func theListKeepsStepWithTheStoreWhileDeletingTheMiddleOne() throws {
        let container = try ModelContainer(
            for: KumihimoProject.self, configurations: ModelConfiguration(isStoredInMemoryOnly: true)
        )
        for day in 1...5 {
            container.mainContext.insert(KumihimoProject(
                name: "作品\(day)", threadCount: 8, updatedAt: Date(timeIntervalSince1970: Double(day) * 86_400)
            ))
        }
        try container.mainContext.save()
        let store = HomeProjectStore(context: container.mainContext)
        let state = HomeViewState()
        func kept() throws -> Set<UUID> {
            Set(try container.mainContext.fetch(FetchDescriptor<KumihimoProject>()).map(\.id))
        }
        store.load()

        for left in [4, 3, 2] {
            let before = store.projects.map(\.id)
            let middle = store.projects[before.count / 2]
            let id = middle.id

            state.requestDeletion(of: middle)
            #expect(state.showsDeleteConfirmation)
            #expect(store.projects.map(\.id) == before)
            state.cancelDeletion()
            #expect(!state.showsDeleteConfirmation)
            #expect(store.projects.map(\.id) == before)
            #expect(try kept() == Set(before))

            state.requestDeletion(of: middle)
            state.confirmDeletion(using: store)
            #expect(!state.showsDeleteConfirmation && !state.showsDeletionError)
            #expect(store.projects.map(\.id) == before.filter { $0 != id })
            #expect(store.projects.count == left)
            #expect(try kept() == Set(store.projects.map(\.id)))
        }
    }

    private func makeContainerWithProject() throws -> (ModelContainer, KumihimoProject) {
        let configuration = ModelConfiguration(isStoredInMemoryOnly: true)
        let container = try ModelContainer(
            for: KumihimoProject.self,
            configurations: configuration
        )
        let project = KumihimoProject(
            name: "削除テスト",
            braidTypeName: "テスト組み",
            threadCount: 4
        )
        container.mainContext.insert(project)
        try container.mainContext.save()
        return (container, project)
    }
}
